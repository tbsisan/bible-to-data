#!/usr/bin/env python3
"""Measure exact-label and reviewed-family agreement in synthesis outputs."""

from __future__ import annotations

import argparse
import itertools
import json
import statistics
from collections import Counter
from pathlib import Path
from typing import Any

from extract_topic_synthesis_topics import normalize_label


def read_object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def similarity_summary(sets: dict[str, set[str]]) -> dict[str, Any]:
    sizes = [len(values) for values in sets.values()]
    similarities = [
        len(left & right) / len(left | right)
        for left, right in itertools.combinations(sets.values(), 2)
    ]
    return {
        "model_count": len(sets),
        "distinct_values": len(set().union(*sets.values())),
        "set_size": {
            "minimum": min(sizes),
            "median": statistics.median(sizes),
            "mean": statistics.mean(sizes),
            "maximum": max(sizes),
        },
        "pairwise_jaccard": {
            "pair_count": len(similarities),
            "minimum": min(similarities),
            "median": statistics.median(similarities),
            "mean": statistics.mean(similarities),
            "maximum": max(similarities),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extraction", required=True, type=Path)
    parser.add_argument("--family-map", required=True, type=Path)
    parser.add_argument("--previous-scores", required=True, type=Path)
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument(
        "--score-families-output",
        type=Path,
        help="Also write a score_topic_families.py-compatible family file",
    )
    args = parser.parse_args()

    extraction = read_object(args.extraction)
    family_map = read_object(args.family_map)
    previous = read_object(args.previous_scores)
    mapping = family_map["normalized_label_to_family"]
    family_definitions = family_map["families"]
    core_order = family_map["explicit_core_order"]

    response_records = extraction.get("responses")
    if not isinstance(response_records, list):
        raise ValueError("extraction has no responses array")
    new_labels: dict[str, set[str]] = {}
    new_families: dict[str, set[str]] = {}
    raw_topics: dict[str, list[str]] = {}
    for response in response_records:
        model = response["model"]
        topic_records = response["topic_records"]
        labels = {topic["normalized_label"] for topic in topic_records}
        missing = sorted(labels - set(mapping))
        if missing:
            raise ValueError(
                f"{model} has unmapped normalized labels: {missing}"
            )
        new_labels[model] = labels
        new_families[model] = {mapping[label] for label in labels}
        raw_topics[model] = response["topics"]

    previous_scores = previous.get("model_scores")
    if not isinstance(previous_scores, list) or len(previous_scores) < args.top:
        raise ValueError("previous score file has too few model scores")
    top_scores = previous_scores[: args.top]
    top_models = [score["model"] for score in top_scores]
    missing_top = [model for model in top_models if model not in new_labels]
    if missing_top:
        raise ValueError(f"top models missing from synthesis run: {missing_top}")
    previous_top_labels = {
        score["model"]: {
            normalize_label(topic)
            for topic in score["candidate_topics"]
        }
        for score in top_scores
    }
    new_top_labels = {model: new_labels[model] for model in top_models}
    new_top_families = {model: new_families[model] for model in top_models}

    all_support = Counter(
        family
        for families in new_families.values()
        for family in families
    )
    top_support = Counter(
        family
        for families in new_top_families.values()
        for family in families
    )
    support_rows = [
        {
            "family_id": family_id,
            "family": definition["label"],
            "classification": definition["classification"],
            "all_models": all_support[family_id],
            "top_models": top_support[family_id],
        }
        for family_id, definition in family_definitions.items()
    ]
    support_rows.sort(
        key=lambda row: (
            -row["top_models"],
            -row["all_models"],
            row["family"],
        )
    )
    core_set = set(core_order)
    top_model_rows = []
    for rank, model in enumerate(top_models, start=1):
        families = new_families[model]
        top_model_rows.append(
            {
                "previous_rank": rank,
                "model": model,
                "topic_count": len(raw_topics[model]),
                "topics": raw_topics[model],
                "core_families": [
                    family_definitions[family_id]["label"]
                    for family_id in core_order
                    if family_id in families
                ],
                "missing_core_families": [
                    family_definitions[family_id]["label"]
                    for family_id in core_order
                    if family_id not in families
                ],
                "other_families": [
                    family_definitions[family_id]["label"]
                    for family_id in families - core_set
                ],
            }
        )

    output = {
        "reference": extraction.get("reference"),
        "extraction": str(args.extraction),
        "family_map": str(args.family_map),
        "previous_scores": str(args.previous_scores),
        "all_new_exact_labels": similarity_summary(new_labels),
        "all_new_reviewed_families": similarity_summary(new_families),
        "previous_top_exact_labels": similarity_summary(
            previous_top_labels
        ),
        "new_top_exact_labels": similarity_summary(new_top_labels),
        "new_top_reviewed_families": similarity_summary(new_top_families),
        "family_support": support_rows,
        "all_models_with_every_core_family": sorted(
            model
            for model, families in new_families.items()
            if core_set <= families
        ),
        "top_models_with_every_core_family": [
            model
            for model in top_models
            if core_set <= new_families[model]
        ],
        "top_model_results": top_model_rows,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    if args.score_families_output:
        raw_labels_by_family: dict[str, set[str]] = {
            family_id: set() for family_id in family_definitions
        }
        for response in response_records:
            for topic in response["topic_records"]:
                family_id = mapping[topic["normalized_label"]]
                raw_labels_by_family[family_id].add(topic["raw_label"])
        score_config = {
            "reference": extraction.get("reference"),
            "review_note": family_map.get("review_principle"),
            "families": [
                {
                    "id": family_id,
                    "label": definition["label"],
                    "candidate": family_id in core_set,
                    "labels": sorted(
                        {
                            label.strip().casefold(): label
                            for label in raw_labels_by_family[family_id]
                        }.values(),
                        key=str.casefold,
                    ),
                }
                for family_id, definition in family_definitions.items()
            ],
        }
        args.score_families_output.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        args.score_families_output.write_text(
            json.dumps(score_config, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    print(
        f"wrote agreement metrics for {len(new_labels)} synthesis responses "
        f"and the previous top {len(top_models)} to {args.output}"
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        raise SystemExit(f"error: {exc}")
