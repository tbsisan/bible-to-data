#!/usr/bin/env python3
"""Build the blinded ranking app from local virtue and vice clusters."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from build_cluster_ranking_app import ordered_clusters, response_models, write_app
from ranking_passage_context import DEFAULT_CATALOG, load_passage_context


ROOT = Path(__file__).resolve().parents[2]


def build_data(
    clusters_path: Path, models: dict[str, str], title: str, source_prefix: str, passage: dict[str, str],
) -> dict[str, Any]:
    source = json.loads(clusters_path.read_text(encoding="utf-8"))
    clusters = source.get("clusters")
    if not isinstance(clusters, list):
        raise ValueError(f"{clusters_path}: no clusters array")
    ordered = []
    for trait_type in ("virtue", "vice"):
        ordered.extend(ordered_clusters([cluster for cluster in clusters if cluster.get("trait_type") == trait_type]))

    groups = []
    for cluster in ordered:
        trait_type = cluster.get("trait_type")
        members = cluster.get("members")
        if trait_type not in {"virtue", "vice"} or not isinstance(members, list) or not members:
            raise ValueError(f"{clusters_path}: invalid moral-trait cluster")
        candidates = []
        for member in members:
            if not isinstance(member, dict) or not isinstance(member.get("text"), str):
                raise ValueError(f"{clusters_path}: invalid cluster member")
            response_ids = member.get("response_ids")
            if not isinstance(response_ids, list) or not all(response_id in models for response_id in response_ids):
                raise ValueError(f"{clusters_path}: member has unknown response IDs")
            candidates.append({
                "text": member["text"],
                "models": sorted(models[response_id] for response_id in response_ids),
                "trait_type": trait_type,
            })
        label = trait_type.capitalize()
        groups.append({
            "id": cluster["cluster_id"],
            "title": f"{label}: {members[0]['text']}",
            "description": (
                f"Local {trait_type} embedding cluster. Nearby {trait_type} groups are ordered by semantic similarity; "
                "review whether its wording variants identify the same evaluated quality."
            ),
            "trait_type": trait_type,
            "candidates": candidates,
        })
    return {
        "title": title,
        "source_prefix": source_prefix,
        "passage": passage,
        "models": sorted(models.values()),
        "groups": groups,
        "ui": {
            "headline": "Blind virtue/vice-response ranking",
            "item_singular": "moral trait",
            "item_plural": "moral traits",
            "assessment_label": "Trait assessment",
            "lede": "Rank equivalent virtue or vice wording without seeing the model, then assess how strongly the passage supports the trait itself.",
            "invalid_candidate_help": "malformed, wrongly grouped, or not actually a virtue/vice label",
        },
        "rating_scale": [
            {"id": "mandatory", "label": "Mandatory", "weight": 5},
            {"id": "very_good", "label": "Very good", "weight": 4},
            {"id": "good", "label": "Good", "weight": 3},
            {"id": "fair", "label": "Fair", "weight": 1},
            {"id": "questionable", "label": "Questionable", "weight": 0.5},
            {"id": "reject", "label": "Reject", "weight": -1},
            {"id": "invalid", "label": "Entire trait invalid", "penalty": 50},
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clusters", type=Path, required=True)
    parser.add_argument("--records-dir", type=Path, required=True)
    parser.add_argument("--filename-glob", required=True)
    parser.add_argument("--include-needs-review", action="store_true")
    parser.add_argument("--reference", required=True)
    parser.add_argument("--translation", default="TIB")
    parser.add_argument("--source-envelope", type=Path, help="Override the source envelope selected by reference and translation")
    parser.add_argument("--passage-context-catalog", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--source-prefix", required=True)
    args = parser.parse_args()
    models = response_models(args.records_dir, args.filename_glob, args.reference, [], args.include_needs_review)
    data = build_data(
        args.clusters,
        models,
        args.title,
        args.source_prefix,
        load_passage_context(args.reference, args.translation, args.source_envelope, args.passage_context_catalog),
    )
    write_app(args.output_dir, data)
    print(
        f"Built {len(data['groups'])} virtue/vice groups from {len(data['models'])} model responses: "
        f"{args.output_dir / 'index.html'}"
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        raise SystemExit(f"error: {exc}")
