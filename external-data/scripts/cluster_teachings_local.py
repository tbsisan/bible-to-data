#!/usr/bin/env python3
"""Cluster anonymized teaching labels locally with embeddings, without an LLM.

Exact-normalized labels are bundled before semantic clustering. The output is a
review artifact: it never selects a canonical teaching wording or discards a
label.
"""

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


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "external-data" / "derived-untracked" / "luke-pilot" / "luke-12-13-34--TIB--temp-0--teachings-anonymized.json"
DEFAULT_OUTPUT = ROOT / "external-data" / "derived-untracked" / "luke-pilot" / "luke-12-13-34--TIB--temp-0--teaching-clusters.json"
DEFAULT_MODEL = "BAAI/bge-small-en-v1.5"
DEFAULT_DISTANCE_THRESHOLD = 0.30


def normalized_label(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", text.lower())).strip()


def read_labels(path: Path) -> list[dict[str, str]]:
    source = json.loads(path.read_text(encoding="utf-8"))
    records = source.get("records")
    if not isinstance(records, list):
        raise ValueError("input has no records array")
    labels = []
    for record in records:
        if not isinstance(record, dict) or not isinstance(record.get("response_id"), str):
            raise ValueError("every record must have a response_id")
        teachings = record.get("teachings")
        if not isinstance(teachings, list):
            raise ValueError(f"{record['response_id']}: teachings must be an array")
        for teaching in teachings:
            if not isinstance(teaching, list) or not all(isinstance(label, str) for label in teaching):
                raise ValueError(f"{record['response_id']}: teaching labels must be string arrays")
            labels.extend({"text": label, "response_id": record["response_id"]} for label in teaching if label.strip())
    return labels


def exact_bundles(labels: list[dict[str, str]]) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for label in labels:
        grouped[normalized_label(label["text"])].append(label)
    bundles = []
    for key, members in grouped.items():
        text_counts: dict[str, int] = defaultdict(int)
        for member in members:
            text_counts[member["text"]] += 1
        text = sorted(text_counts, key=lambda value: (-text_counts[value], value.casefold()))[0]
        bundles.append({
            "text": text,
            "normalized": key,
            "occurrences": len(members),
            "response_ids": sorted({member["response_id"] for member in members}),
            "variants": [{"text": value, "occurrences": text_counts[value]} for value in sorted(text_counts, key=str.casefold)],
        })
    return sorted(bundles, key=lambda bundle: bundle["text"].casefold())


def pairwise_similarity(embeddings: np.ndarray, indices: list[int]) -> dict[str, float] | None:
    if len(indices) < 2:
        return None
    values = [float(embeddings[left] @ embeddings[right]) for position, left in enumerate(indices) for right in indices[position + 1:]]
    return {"minimum": round(min(values), 4), "average": round(sum(values) / len(values), 4), "maximum": round(max(values), 4)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument(
        "--distance-threshold",
        type=float,
        default=DEFAULT_DISTANCE_THRESHOLD,
        help=(
            "Complete-linkage cosine distance cutoff; higher values make broader "
            "initial groups (default: 0.30, roughly 0.70 minimum similarity)."
        ),
    )
    args = parser.parse_args()
    if not 0 < args.distance_threshold < 1:
        parser.error("--distance-threshold must be between 0 and 1")

    labels = read_labels(args.input)
    bundles = exact_bundles(labels)
    encoder = TextEmbedding(model_name=args.model)
    embeddings = np.asarray(list(encoder.embed([bundle["text"] for bundle in bundles])), dtype=np.float32)
    embeddings /= np.linalg.norm(embeddings, axis=1, keepdims=True)
    if len(bundles) == 1:
        cluster_labels = np.array([0])
    else:
        cluster_labels = AgglomerativeClustering(
            n_clusters=None,
            metric="cosine",
            linkage="complete",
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
            "clustering": "agglomerative complete linkage over cosine distance",
            "distance_threshold": args.distance_threshold,
            "review_note": "Clusters are intentionally broad similarity proposals. Complete linkage requires every member pair to meet the cutoff; review and split or merge clusters before consolidation.",
        },
        "input": str(args.input),
        "label_occurrences": len(labels),
        "exact_normalized_bundles": len(bundles),
        "clusters": clusters,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    multi_member = sum(cluster["member_count"] > 1 for cluster in clusters)
    print(f"wrote {len(clusters)} clusters ({multi_member} semantic multi-member clusters) from {len(bundles)} normalized labels to {args.output}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2)
