#!/usr/bin/env python3
"""Cluster extracted model topic labels locally with embeddings, without an LLM."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
from fastembed import TextEmbedding
from sklearn.cluster import AgglomerativeClustering


DEFAULT_MODEL = "BAAI/bge-small-en-v1.5"


def normalized_label(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", text.lower())).strip()


def read_bundles(path: Path) -> list[dict[str, Any]]:
    source = json.loads(path.read_text(encoding="utf-8"))
    responses = source.get("responses")
    if not isinstance(responses, list):
        raise ValueError("input has no responses array")
    grouped: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for response in responses:
        if not isinstance(response, dict) or not isinstance(response.get("response_id"), str):
            raise ValueError("every response needs response_id")
        topics = response.get("topics")
        if not isinstance(topics, list) or not all(isinstance(topic, str) and topic.strip() for topic in topics):
            raise ValueError(f"{response['response_id']}: topics must be a nonempty string array")
        for topic in topics:
            grouped[normalized_label(topic)].append((topic, response["response_id"]))
    bundles = []
    for normalized, members in grouped.items():
        variants: dict[str, int] = defaultdict(int)
        for text, _ in members:
            variants[text] += 1
        text = sorted(variants, key=lambda value: (-variants[value], value.casefold()))[0]
        bundles.append({
            "text": text,
            "normalized": normalized,
            "occurrences": len(members),
            "response_ids": sorted({response_id for _, response_id in members}),
            "variants": [
                {"text": value, "occurrences": variants[value]}
                for value in sorted(variants, key=str.casefold)
            ],
        })
    return sorted(bundles, key=lambda bundle: bundle["text"].casefold())


def pairwise_similarity(embeddings: np.ndarray, indices: list[int]) -> dict[str, float] | None:
    if len(indices) < 2:
        return None
    values = [
        float(embeddings[left] @ embeddings[right])
        for offset, left in enumerate(indices)
        for right in indices[offset + 1 :]
    ]
    return {"minimum": round(min(values), 4), "average": round(sum(values) / len(values), 4), "maximum": round(max(values), 4)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="Output from extract_model_topics.py")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument(
        "--linkage",
        choices=("complete", "average", "single"),
        default="complete",
        help="Agglomerative linkage strategy (default: complete)",
    )
    parser.add_argument("--distance-threshold", type=float, default=0.30)
    args = parser.parse_args()
    if not 0 < args.distance_threshold < 1:
        parser.error("--distance-threshold must be between 0 and 1")

    bundles = read_bundles(args.input)
    encoder = TextEmbedding(model_name=args.model)
    embeddings = np.asarray(list(encoder.embed([bundle["text"] for bundle in bundles])), dtype=np.float32)
    embeddings /= np.linalg.norm(embeddings, axis=1, keepdims=True)
    if len(bundles) == 1:
        cluster_labels = np.array([0])
    else:
        cluster_labels = AgglomerativeClustering(
            n_clusters=None,
            metric="cosine",
            linkage=args.linkage,
            distance_threshold=args.distance_threshold,
        ).fit_predict(embeddings)
    grouped: dict[int, list[int]] = defaultdict(list)
    for index, cluster_id in enumerate(cluster_labels):
        grouped[int(cluster_id)].append(index)
    clusters = []
    for number, indices in enumerate(sorted(grouped.values(), key=lambda values: (-len(values), min(values))), start=1):
        centroid = embeddings[indices].mean(axis=0)
        centroid /= np.linalg.norm(centroid)
        clusters.append({
            "cluster_id": f"cluster_{number:03d}",
            "member_count": len(indices),
            "response_support": len(set().union(*(set(bundles[index]["response_ids"]) for index in indices))),
            "pairwise_cosine_similarity": pairwise_similarity(embeddings, indices),
            "centroid_embedding": [round(float(value), 6) for value in centroid],
            "members": [bundles[index] for index in indices],
        })
    output = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "method": {
            "embedding_model": args.model,
            "clustering": f"agglomerative {args.linkage} linkage over cosine distance",
            "distance_threshold": args.distance_threshold,
            "review_note": "Exact-normalized labels are bundled before semantic clustering. Clusters are similarity proposals only; inspect and revise them before canonicalizing.",
        },
        "input": str(args.input),
        "exact_normalized_bundles": len(bundles),
        "clusters": clusters,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(clusters)} clusters from {len(bundles)} exact-normalized labels to {args.output}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2)
