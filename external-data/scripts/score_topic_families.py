#!/usr/bin/env python3
"""Score model topic coverage against reviewable semantic topic families."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any


def die(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(2)


def read_object(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        die(f"could not read {path}: {exc}")
    if not isinstance(value, dict):
        die(f"{path} must contain a JSON object")
    return value


def labels_for(family: dict[str, Any], path: Path) -> set[str]:
    labels = family.get("labels")
    if not isinstance(labels, list) or not labels or not all(isinstance(label, str) and label.strip() for label in labels):
        die(f"{path}: every family needs a nonempty string labels array")
    normalized = [label.strip().casefold() for label in labels]
    if len(normalized) != len(set(normalized)):
        die(
            f"{path}: family {family.get('id', '<unknown>')!r} has labels that "
            "differ only by case or surrounding whitespace"
        )
    return set(normalized)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--topics", type=Path, required=True, help="Output from extract_model_topics.py")
    parser.add_argument("--families", type=Path, required=True, help="Reviewable family configuration JSON")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    topics_source = read_object(args.topics)
    family_source = read_object(args.families)
    responses = topics_source.get("responses")
    families = family_source.get("families")
    if not isinstance(responses, list):
        die(f"{args.topics}: missing responses array")
    if not isinstance(families, list) or not families:
        die(f"{args.families}: missing nonempty families array")

    normalized_families = []
    seen_ids: set[str] = set()
    for family in families:
        if not isinstance(family, dict):
            die(f"{args.families}: every family must be an object")
        family_id = family.get("id")
        label = family.get("label")
        if not isinstance(family_id, str) or not family_id or not isinstance(label, str) or not label:
            die(f"{args.families}: every family needs string id and label")
        if family_id in seen_ids:
            die(f"{args.families}: duplicate family id {family_id!r}")
        seen_ids.add(family_id)
        normalized_families.append({
            "id": family_id,
            "label": label,
            "candidate": bool(family.get("candidate", False)),
            "labels": sorted(labels_for(family, args.families)),
        })

    candidate_ids = {family["id"] for family in normalized_families if family["candidate"]}
    if not candidate_ids:
        die(f"{args.families}: mark at least one family candidate: true")

    family_counts = {family["id"]: 0 for family in normalized_families}
    scored_responses = []
    for response in responses:
        if not isinstance(response, dict) or not isinstance(response.get("model"), str):
            die(f"{args.topics}: every response needs a model")
        topic_values = response.get("topics")
        if not isinstance(topic_values, list) or not all(isinstance(topic, str) for topic in topic_values):
            die(f"{args.topics}: {response['model']}: topics must be a string array")
        normalized_topics = {topic.strip().casefold() for topic in topic_values}
        matched = []
        matched_labels: set[str] = set()
        for family in normalized_families:
            labels = set(family["labels"])
            overlap = sorted(normalized_topics & labels)
            if overlap:
                family_counts[family["id"]] += 1
                matched.append({"id": family["id"], "label": family["label"], "matched_labels": overlap})
                matched_labels.update(overlap)
        candidate_matches = [item for item in matched if item["id"] in candidate_ids]
        scored_responses.append({
            "response_id": response.get("response_id"),
            "model": response["model"],
            "status": response.get("status", "unknown"),
            "candidate_hits": len(candidate_matches),
            "candidate_total": len(candidate_ids),
            "candidate_families": candidate_matches,
            "other_families": [item for item in matched if item["id"] not in candidate_ids],
            "unmapped_topics": [topic for topic in topic_values if topic.strip().casefold() not in matched_labels],
        })

    scored_responses.sort(key=lambda row: (-row["candidate_hits"], len(row["unmapped_topics"]), row["model"]))
    output = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "topics_input": str(args.topics),
        "families_input": str(args.families),
        "reference": family_source.get("reference") or topics_source.get("reference"),
        "families": [{**family, "model_count": family_counts[family["id"]]} for family in normalized_families],
        "candidate_total": len(candidate_ids),
        "model_scores": scored_responses,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(scored_responses)} model scores across {len(normalized_families)} families to {args.output}")


if __name__ == "__main__":
    main()
