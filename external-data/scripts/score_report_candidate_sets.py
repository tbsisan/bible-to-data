#!/usr/bin/env python3
"""Rank report-level canonical-topic sets against a reviewed target set."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import textwrap
from functools import lru_cache
from pathlib import Path
from typing import Any

from extract_report_candidate_topics import normalize_label


def read_object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def levenshtein_distance(left: str, right: str) -> int:
    if len(left) < len(right):
        left, right = right, left
    previous = list(range(len(right) + 1))
    for left_index, left_character in enumerate(left, start=1):
        current = [left_index]
        for right_index, right_character in enumerate(right, start=1):
            current.append(
                min(
                    current[-1] + 1,
                    previous[right_index] + 1,
                    previous[right_index - 1]
                    + (left_character != right_character),
                )
            )
        previous = current
    return previous[-1]


def normalized_levenshtein_similarity(left: str, right: str) -> float:
    denominator = max(len(left), len(right))
    if denominator == 0:
        return 1.0
    return 1.0 - levenshtein_distance(left, right) / denominator


def validate_families(config: dict[str, Any], path: Path) -> list[dict[str, Any]]:
    families = config.get("families")
    if not isinstance(families, list) or not families:
        raise ValueError(f"{path}: missing nonempty families array")
    validated = []
    seen_ids: set[str] = set()
    for family in families:
        if not isinstance(family, dict):
            raise ValueError(f"{path}: every family must be an object")
        family_id = family.get("id")
        label = family.get("label")
        patterns = family.get("eligible_patterns")
        if not isinstance(family_id, str) or not family_id:
            raise ValueError(f"{path}: every family needs a nonempty id")
        if family_id in seen_ids:
            raise ValueError(f"{path}: duplicate family id {family_id!r}")
        if not isinstance(label, str) or not label:
            raise ValueError(f"{path}: family {family_id!r} needs a label")
        if (
            not isinstance(patterns, list)
            or not patterns
            or not all(isinstance(pattern, str) for pattern in patterns)
        ):
            raise ValueError(
                f"{path}: family {family_id!r} needs eligible_patterns"
            )
        try:
            compiled = [re.compile(pattern) for pattern in patterns]
        except re.error as exc:
            raise ValueError(
                f"{path}: invalid regex for family {family_id!r}: {exc}"
            ) from exc
        seen_ids.add(family_id)
        validated.append(
            {
                **family,
                "normalized_label": normalize_label(label),
                "compiled_patterns": compiled,
            }
        )
    return validated


def eligible(topic: str, family: dict[str, Any]) -> bool:
    return any(pattern.search(topic) for pattern in family["compiled_patterns"])


def best_assignment(
    topics: list[dict[str, str]],
    families: list[dict[str, Any]],
) -> tuple[int, float, tuple[tuple[int, int, float], ...]]:
    similarities = {
        (family_index, topic_index): normalized_levenshtein_similarity(
            topic["normalized_label"],
            family["normalized_label"],
        )
        for family_index, family in enumerate(families)
        for topic_index, topic in enumerate(topics)
        if eligible(topic["normalized_label"], family)
    }

    @lru_cache(maxsize=None)
    def search(
        family_index: int,
        used_topics: int,
    ) -> tuple[int, float, tuple[tuple[int, int, float], ...]]:
        if family_index == len(families):
            return 0, 0.0, ()
        best = search(family_index + 1, used_topics)
        for topic_index in range(len(topics)):
            if used_topics & (1 << topic_index):
                continue
            similarity = similarities.get((family_index, topic_index))
            if similarity is None:
                continue
            hits, similarity_sum, assignments = search(
                family_index + 1,
                used_topics | (1 << topic_index),
            )
            candidate = (
                hits + 1,
                similarity_sum + similarity,
                ((family_index, topic_index, similarity),) + assignments,
            )
            if candidate[:2] > best[:2]:
                best = candidate
            elif candidate[:2] == best[:2]:
                candidate_signature = tuple(
                    (item[0], topics[item[1]]["normalized_label"])
                    for item in candidate[2]
                )
                best_signature = tuple(
                    (item[0], topics[item[1]]["normalized_label"])
                    for item in best[2]
                )
                if candidate_signature < best_signature:
                    best = candidate
        return best

    return search(0, 0)


def score_record(
    record: dict[str, Any],
    families: list[dict[str, Any]],
    hit_points: float,
    extra_penalty: float,
    text_weight: float,
) -> dict[str, Any]:
    topics = [
        {
            "raw_label": topic["raw_label"],
            "normalized_label": topic["normalized_label"],
        }
        for topic in record.get("candidate_topics", [])
        if isinstance(topic, dict)
        and isinstance(topic.get("raw_label"), str)
        and isinstance(topic.get("normalized_label"), str)
    ]
    hits, similarity_sum, assignment_values = best_assignment(topics, families)
    assignments = []
    used_topic_indices: set[int] = set()
    matched_family_indices: set[int] = set()
    for family_index, topic_index, similarity in assignment_values:
        used_topic_indices.add(topic_index)
        matched_family_indices.add(family_index)
        assignments.append(
            {
                "family_id": families[family_index]["id"],
                "family_label": families[family_index]["label"],
                "candidate_label": topics[topic_index]["raw_label"],
                "normalized_levenshtein_similarity": round(similarity, 6),
            }
        )
    extras = [
        topic["raw_label"]
        for topic_index, topic in enumerate(topics)
        if topic_index not in used_topic_indices
    ]
    missed = [
        family["label"]
        for family_index, family in enumerate(families)
        if family_index not in matched_family_indices
    ]
    false_negatives = len(families) - hits
    precision = hits / len(topics) if topics else 0.0
    recall = hits / len(families)
    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall
        else 0.0
    )
    family_points = hits * hit_points
    extra_topic_penalty = len(extras) * extra_penalty
    text_similarity_points = similarity_sum * text_weight
    total_score = (
        family_points - extra_topic_penalty + text_similarity_points
    )
    return {
        "model": record["model"],
        "status": record.get("response_status", "unknown"),
        "candidate_topics": [topic["raw_label"] for topic in topics],
        "candidate_topic_count": len(topics),
        "family_hits": hits,
        "family_total": len(families),
        "false_negatives": false_negatives,
        "extra_topic_count": len(extras),
        "precision": round(precision, 6),
        "recall": round(recall, 6),
        "f1": round(f1, 6),
        "family_points": round(family_points, 6),
        "extra_topic_penalty": round(extra_topic_penalty, 6),
        "text_similarity_sum": round(similarity_sum, 6),
        "text_similarity_weight": round(text_weight, 6),
        "text_similarity_points": round(text_similarity_points, 6),
        "total_score": round(total_score, 6),
        "assignments": assignments,
        "missed_families": missed,
        "extra_topics": extras,
    }


def markdown_report(
    scores: list[dict[str, Any]],
    config: dict[str, Any],
    top_count: int,
    hit_points: float,
    extra_penalty: float,
    text_weight: float,
) -> str:
    target_labels = [family["label"] for family in config["families"]]
    lines = [
        f"# {config.get('name', 'Canonical-topic response ranking')}",
        "",
        "## Scoring",
        "",
        "Preferred set:",
        "",
        *[
            f"{index}. {label}"
            for index, label in enumerate(target_labels, start=1)
        ],
        "",
        textwrap.fill(
            f"Each one-to-one family hit earns {hit_points:g} points. Each "
            f"unmatched extra candidate costs {extra_penalty:g} point. "
            "Normalized Levenshtein similarity is summed across every matched "
            f"family and multiplied by {text_weight:g}, for a maximum of "
            f"{len(target_labels) * text_weight:g} text points.",
            width=100,
        ),
        "",
        "## Top models",
        "",
        "| Rank | Model | Status | Hits | Extras | LD sum | Text points | Total |",
        "|---:|---|---|---:|---:|---:|---:|---:|",
    ]
    for rank, score in enumerate(scores[:top_count], start=1):
        lines.append(
            f"| {rank} | {score['model']} | {score['status']} | "
            f"{score['family_hits']}/{score['family_total']} | "
            f"{score['extra_topic_count']} | "
            f"{score['text_similarity_sum']:.3f} | "
            f"{score['text_similarity_points']:.3f} | "
            f"{score['total_score']:.3f} |"
        )
    for rank, score in enumerate(scores[:top_count], start=1):
        lines += [
            "",
            f"### {rank}. {score['model']}",
            "",
        ]
        assignment_by_label = {
            assignment["candidate_label"]: assignment
            for assignment in score["assignments"]
        }
        for index, label in enumerate(score["candidate_topics"], start=1):
            assignment = assignment_by_label.get(label)
            if assignment:
                lines.append(
                    f"{index}. **{label}** → {assignment['family_label']} "
                    f"(Levenshtein {assignment['normalized_levenshtein_similarity']:.3f})"
                )
            else:
                lines.append(f"{index}. {label} — extra")
        if score["missed_families"]:
            lines += [
                "",
                "Missed: " + ", ".join(score["missed_families"]) + ".",
            ]
    lines += [
        "",
        "## Caveats",
        "",
        textwrap.fill(
            "Text similarity breaks close semantic scores; it does not decide "
            "whether a label belongs to a family. Eligibility is controlled by "
            "the reviewed regex rules in the target configuration.",
            width=100,
        ),
        textwrap.fill(
            "A compound candidate label can match only one preferred family. "
            "This preserves the preferred set's decision to keep concepts such "
            "as generosity and non-possessiveness separate.",
            width=100,
        ),
        textwrap.fill(
            "`needs_review` reports are included when their candidate-set "
            "section is present; that status is shown and is not silently "
            "treated as a topic error.",
            width=100,
        ),
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--report-output", type=Path)
    parser.add_argument("--top", type=int, default=5)
    parser.add_argument(
        "--text-weight",
        type=float,
        help="Override the target configuration's Levenshtein-similarity weight",
    )
    parser.add_argument(
        "--extra-penalty",
        type=float,
        help="Override the target configuration's unmatched-extra penalty",
    )
    args = parser.parse_args()
    if args.top < 1:
        parser.error("--top must be positive")

    source = read_object(args.input)
    config = read_object(args.target)
    families = validate_families(config, args.target)
    scoring = config.get("scoring")
    if not isinstance(scoring, dict):
        raise ValueError(f"{args.target}: missing scoring object")
    hit_points = float(scoring.get("hit_points", 10))
    extra_penalty = (
        args.extra_penalty
        if args.extra_penalty is not None
        else float(scoring.get("extra_topic_penalty", 1))
    )
    text_weight = (
        args.text_weight
        if args.text_weight is not None
        else float(scoring.get("text_similarity_weight", 1))
    )
    if extra_penalty < 0:
        parser.error("--extra-penalty must not be negative")
    if text_weight < 0:
        parser.error("--text-weight must not be negative")
    records = source.get("records")
    if not isinstance(records, list):
        raise ValueError(f"{args.input}: missing records array")

    scores = [
        score_record(
            record,
            families,
            hit_points,
            extra_penalty,
            text_weight,
        )
        for record in records
        if isinstance(record, dict)
        and record.get("candidate_section_present")
        and isinstance(record.get("model"), str)
    ]
    scores.sort(
        key=lambda score: (
            -score["total_score"],
            -score["family_hits"],
            (
                score["extra_topic_count"]
                if extra_penalty > 0
                else 0
            ),
            -score["text_similarity_sum"],
            score["model"],
        )
    )
    for rank, score in enumerate(scores, start=1):
        score["rank"] = rank
    output = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "input": str(args.input),
        "target": str(args.target),
        "reference": config.get("reference"),
        "scoring": {
            "family_assignment": "maximum one-to-one semantic matching",
            "family_hit_points": hit_points,
            "extra_topic_penalty": extra_penalty,
            "text_similarity_sum": (
                "sum of normalized Levenshtein similarities across every "
                "matched candidate/preferred-label pair"
            ),
            "text_similarity_weight": text_weight,
            "maximum_text_points": len(families) * text_weight,
            "formula": (
                "total = hit_points * family_hits "
                "- extra_topic_penalty * unmatched_extras "
                "+ text_similarity_weight * text_similarity_sum"
            ),
        },
        "preferred_families": [
            {
                key: value
                for key, value in family.items()
                if key not in {"compiled_patterns", "normalized_label"}
            }
            for family in families
        ],
        "model_count": len(scores),
        "model_scores": scores,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"wrote {len(scores)} model scores to {args.output}")
    if args.report_output:
        args.report_output.parent.mkdir(parents=True, exist_ok=True)
        args.report_output.write_text(
            markdown_report(
                scores,
                config,
                args.top,
                hit_points,
                extra_penalty,
                text_weight,
            ),
            encoding="utf-8",
        )
        print(f"wrote top-{args.top} report to {args.report_output}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        raise SystemExit(f"error: {exc}")
