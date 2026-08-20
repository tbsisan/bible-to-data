#!/usr/bin/env python3
"""Cluster anonymized virtue and vice labels locally without an LLM."""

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
DEFAULT_MODEL = "BAAI/bge-small-en-v1.5"
DEFAULT_DISTANCE_THRESHOLD = 0.30


def normalized_label(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", text.lower())).strip()


def read_traits(path: Path) -> list[dict[str, Any]]:
    source = json.loads(path.read_text(encoding="utf-8"))
    records = source.get("records")
    if not isinstance(records, list):
        raise ValueError("input has no records array")
    traits: list[dict[str, Any]] = []
    for record in records:
        response_id = record.get("response_id") if isinstance(record, dict) else None
        values = record.get("traits") if isinstance(record, dict) else None
        if not isinstance(response_id, str) or not isinstance(values, list):
            raise ValueError("every record must contain response_id and traits")
        for value in values:
            if not isinstance(value, dict) or value.get("trait_type") not in {"virtue", "vice"} or not isinstance(value.get("label"), str):
                raise ValueError(f"{response_id}: invalid moral-trait entry")
            traits.append({**value, "response_id": response_id})
    if not traits:
        raise ValueError("input contains no virtue or vice entries")
    return traits


def exact_bundles(traits: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for trait in traits:
        grouped[(trait["trait_type"], normalized_label(trait["label"]))].append(trait)
    bundles = []
    for (trait_type, normalized), members in grouped.items():
        text_counts: dict[str, int] = defaultdict(int)
        for member in members:
            text_counts[member["label"]] += 1
        text = sorted(text_counts, key=lambda value: (-text_counts[value], value.casefold()))[0]
        bundles.append({
            "trait_type": trait_type,
            "text": text,
            "normalized": normalized,
            "occurrences": len(members),
            "response_ids": sorted({member["response_id"] for member in members}),
            "variants": [{"text": value, "occurrences": text_counts[value]} for value in sorted(text_counts, key=str.casefold)],
            "details": [
                {
                    "response_id": member["response_id"],
                    **(
                        {f"passage_{trait_type}": member[f"passage_{trait_type}"]}
                        if f"passage_{trait_type}" in member else {}
                    ),
                    **({"applies_to": member["applies_to"]} if "applies_to" in member else {}),
                    **({"sense": member["sense"]} if "sense" in member else {}),
                    **({"notes": member["notes"]} if "notes" in member else {}),
                    **({"contrasted_with": member["contrasted_with"]} if "contrasted_with" in member else {}),
                    "evidence": member.get("evidence", []),
                    "confidence": member.get("confidence"),
                }
                for member in members
            ],
        })
    return sorted(bundles, key=lambda bundle: (bundle["trait_type"], bundle["text"].casefold()))


def pairwise_similarity(embeddings: np.ndarray, indices: list[int]) -> dict[str, float] | None:
    if len(indices) < 2:
        return None
    values = [float(embeddings[left] @ embeddings[right]) for position, left in enumerate(indices) for right in indices[position + 1:]]
    return {"minimum": round(min(values), 4), "average": round(sum(values) / len(values), 4), "maximum": round(max(values), 4)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--distance-threshold", type=float, default=DEFAULT_DISTANCE_THRESHOLD)
    args = parser.parse_args()
    if not 0 < args.distance_threshold < 1:
        parser.error("--distance-threshold must be between 0 and 1")

    traits = read_traits(args.input)
    bundles = exact_bundles(traits)
    encoder = TextEmbedding(model_name=args.model)
    embeddings = np.asarray(list(encoder.embed([bundle["text"] for bundle in bundles])), dtype=np.float32)
    embeddings /= np.linalg.norm(embeddings, axis=1, keepdims=True)

    clusters: list[dict[str, Any]] = []
    for trait_type in ("virtue", "vice"):
        type_indices = [index for index, bundle in enumerate(bundles) if bundle["trait_type"] == trait_type]
        if not type_indices:
            continue
        if len(type_indices) == 1:
            labels = np.array([0])
        else:
            labels = AgglomerativeClustering(
                n_clusters=None,
                metric="cosine",
                linkage="complete",
                distance_threshold=args.distance_threshold,
            ).fit_predict(embeddings[type_indices])
        grouped: dict[int, list[int]] = defaultdict(list)
        for local_index, cluster_id in enumerate(labels):
            grouped[int(cluster_id)].append(type_indices[local_index])
        ordered = sorted(grouped.values(), key=lambda values: (-len(values), min(values)))
        for number, indices in enumerate(ordered, start=1):
            centroid = embeddings[indices].mean(axis=0)
            centroid /= np.linalg.norm(centroid)
            clusters.append({
                "cluster_id": f"{trait_type}_cluster_{number:03d}",
                "trait_type": trait_type,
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
            "clustering": "separate virtue/vice agglomerative complete linkage over cosine distance",
            "distance_threshold": args.distance_threshold,
            "review_note": "Virtues and vices are never clustered together. Clusters are review proposals and may be merged, split, or corrected in the UI.",
        },
        "input": str(args.input),
        "trait_occurrences": len(traits),
        "exact_normalized_bundles": len(bundles),
        "clusters": clusters,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    counts = {trait_type: sum(cluster["trait_type"] == trait_type for cluster in clusters) for trait_type in ("virtue", "vice")}
    print(
        f"wrote {len(clusters)} clusters ({counts['virtue']} virtue, {counts['vice']} vice) "
        f"from {len(bundles)} normalized labels to {args.output}"
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2)
