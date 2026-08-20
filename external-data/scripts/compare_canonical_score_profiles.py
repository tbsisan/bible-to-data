#!/usr/bin/env python3
"""Compare canonical-topic rankings produced with different text weights."""

from __future__ import annotations

import argparse
import json
import textwrap
from pathlib import Path
from typing import Any


def read_object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def parse_profile(value: str) -> tuple[str, Path]:
    label, separator, path_text = value.partition("=")
    if not separator or not label.strip() or not path_text.strip():
        raise argparse.ArgumentTypeError(
            "profiles must use LABEL=PATH syntax"
        )
    return label.strip(), Path(path_text.strip())


def model_index(profile: dict[str, Any]) -> dict[str, dict[str, Any]]:
    scores = profile.get("model_scores")
    if not isinstance(scores, list):
        raise ValueError("score profile is missing model_scores")
    result = {}
    for score in scores:
        if not isinstance(score, dict) or not isinstance(
            score.get("model"), str
        ):
            raise ValueError("invalid model score entry")
        result[score["model"]] = score
    return result


def profile_weight(profile: dict[str, Any]) -> float:
    scoring = profile.get("scoring")
    if not isinstance(scoring, dict):
        raise ValueError("score profile is missing scoring")
    return float(scoring["text_similarity_weight"])


def render(
    profiles: list[tuple[str, Path, dict[str, Any]]],
    rank_count: int,
    rank_label: str,
    detail_count: int,
    detail_label: str,
) -> str:
    first = profiles[0][2]
    reference = first.get("reference", "Unknown reference")
    preferred = first.get("preferred_families")
    if not isinstance(preferred, list):
        raise ValueError("score profile is missing preferred_families")
    preferred_labels = [family["label"] for family in preferred]
    indexed = {
        label: model_index(profile)
        for label, _, profile in profiles
    }
    detail = next(
        (
            profile
            for label, _, profile in profiles
            if label == detail_label
        ),
        None,
    )
    if detail is None:
        raise ValueError(f"unknown detail profile {detail_label!r}")
    rank_profile = next(
        (
            profile
            for label, _, profile in profiles
            if label == rank_label
        ),
        None,
    )
    if rank_profile is None:
        raise ValueError(f"unknown rank profile {rank_label!r}")

    for label, _, profile in profiles[1:]:
        if profile.get("reference") != reference:
            raise ValueError(f"profile {label!r} has a different reference")
        labels = [
            family["label"]
            for family in profile.get("preferred_families", [])
        ]
        if labels != preferred_labels:
            raise ValueError(
                f"profile {label!r} has a different preferred set"
            )
        if set(indexed[label]) != set(indexed[profiles[0][0]]):
            raise ValueError(f"profile {label!r} has a different model set")

    ordered_models = [
        score["model"]
        for score in rank_profile["model_scores"][:rank_count]
    ]

    lines = [
        f"# Canonical-topic score-weight sensitivity: {reference}",
        "",
        "## Preferred set",
        "",
        *[
            f"{number}. {label}"
            for number, label in enumerate(preferred_labels, start=1)
        ],
        "",
        "## Weight profiles",
        "",
        (
            "Every profile uses the same reviewed one-to-one family "
            "assignments. Only the multiplier on the sum of normalized "
            "Levenshtein similarities changes."
        ),
        "",
        (
            "| Profile | LD weight | Maximum text points | "
            "Family-hit points | Extra-topic penalty |"
        ),
        "|---|---:|---:|---:|---:|",
    ]
    for label, _, profile in profiles:
        scoring = profile["scoring"]
        lines.append(
            f"| {label} | {profile_weight(profile):g}× | "
            f"{float(scoring['maximum_text_points']):g} | "
            f"{float(scoring['family_hit_points']):g} each | "
            f"{float(scoring['extra_topic_penalty']):g} each |"
        )

    zero_extra_penalty = all(
        float(profile["scoring"]["extra_topic_penalty"]) == 0
        for _, _, profile in profiles
    )
    formula = (
        "`total = family-hit points + LD weight × similarity sum`"
        if zero_extra_penalty
        else (
            "`total = family-hit points − extra-topic penalties + "
            "LD weight × similarity sum`"
        )
    )
    lines += [
        "",
        formula,
        (
            "For each accepted match, normalized similarity is "
            "`1 − distance / max(candidate length, preferred-label length)`."
        ),
        *(
            [
                (
                    "Extra topics remain visible but do not affect score or "
                    "rank, including tie-breaking."
                )
            ]
            if zero_extra_penalty
            else []
        ),
        "",
        "Absolute scores are not comparable between profiles; ranks are.",
        "",
        f"## Top-{rank_count} rank sensitivity",
        "",
        (
            f"The roster is the top {rank_count} under {rank_label}. "
            "Each other column shows where those same models rank under "
            "that weight, even when a rank falls outside the top "
            f"{rank_count}."
        ),
        "",
        "| Model | Hits | Extras | "
        + " | ".join(f"{label} rank" for label, _, _ in profiles)
        + " |",
        "|---|---:|---:|" + "---:|" * len(profiles),
    ]
    detail_index = indexed[detail_label]
    for model in ordered_models:
        base = detail_index[model]
        cells = []
        for label, _, _ in profiles:
            score = indexed[label][model]
            cells.append(str(score["rank"]))
        lines.append(
            f"| {model} | {base['family_hits']}/{base['family_total']} | "
            f"{base['extra_topic_count']} | "
            + " | ".join(cells)
            + " |"
        )

    detail_scores = detail["model_scores"][:detail_count]
    detail_weight = profile_weight(detail)
    lines += [
        "",
        f"## Top {detail_count} at {detail_weight:g}× LD",
        "",
        "| Rank | Model | Status | Hits | Extras | LD sum | Text points | Total |",
        "|---:|---|---|---:|---:|---:|---:|---:|",
    ]
    for score in detail_scores:
        lines.append(
            f"| {score['rank']} | {score['model']} | {score['status']} | "
            f"{score['family_hits']}/{score['family_total']} | "
            f"{score['extra_topic_count']} | "
            f"{score['text_similarity_sum']:.3f} | "
            f"{score['text_similarity_points']:.3f} | "
            f"{score['total_score']:.3f} |"
        )

    for score in detail_scores:
        assignments = {
            assignment["candidate_label"]: assignment
            for assignment in score["assignments"]
        }
        lines += [
            "",
            f"### {score['rank']}. {score['model']}",
            "",
        ]
        for number, candidate in enumerate(
            score["candidate_topics"], start=1
        ):
            assignment = assignments.get(candidate)
            if assignment is None:
                lines.append(f"{number}. {candidate} — extra")
            else:
                lines.append(
                    f"{number}. **{candidate}** → "
                    f"{assignment['family_label']} "
                    "(Levenshtein "
                    f"{assignment['normalized_levenshtein_similarity']:.3f})"
                )
        if score["missed_families"]:
            lines += [
                "",
                "Missed: " + ", ".join(score["missed_families"]) + ".",
            ]

    max_hits = len(preferred_labels)
    first_incomplete = next(
        (
            score
            for score in detail["model_scores"]
            if score["family_hits"] < max_hits
        ),
        None,
    )
    lines += [
        "",
        "## Interpretation guardrails",
        "",
        (
            f"At {detail_weight:g}×, one exact label can contribute at most "
            f"{detail_weight:g} naming points, compared with "
            f"{detail['scoring']['family_hit_points']:g} points for finding "
            "the family."
        ),
    ]
    if first_incomplete is not None:
        lines.append(
            f"The highest-ranked incomplete set is rank "
            f"{first_incomplete['rank']} "
            f"({first_incomplete['model']}, "
            f"{first_incomplete['family_hits']}/{max_hits} families)."
        )
    top_coverage = []
    top_models_by_profile = []
    for label, _, profile in profiles:
        incomplete_count = sum(
            score["family_hits"] < max_hits
            for score in profile["model_scores"][:rank_count]
        )
        top_coverage.append(
            f"{label}: {incomplete_count} incomplete"
        )
        top_models_by_profile.append(
            f"{label}: {profile['model_scores'][0]['model']}"
        )
    lines += [
        textwrap.fill(
            "Incomplete sets in each top "
            f"{rank_count}: " + "; ".join(top_coverage) + ".",
            width=100,
        ),
        textwrap.fill(
            "First-place model by profile: "
            + "; ".join(top_models_by_profile)
            + ".",
            width=100,
        ),
    ]
    lines += [
        (
            "Levenshtein similarity affects every accepted family match, "
            "but it never creates a family match. Semantic eligibility "
            "continues to come from the reviewed target configuration."
        ),
        (
            "A compound candidate label can match only one preferred family, "
            "so wording cannot make a merged label count twice."
        ),
        (
            "`needs_review` is retained from the response extraction and is "
            "shown independently of the candidate-set score."
        ),
        "",
        "## Inputs",
        "",
    ]
    for label, path, _ in profiles:
        lines.append(f"- {label}: `{path}`")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--profile",
        action="append",
        required=True,
        type=parse_profile,
        help="Score profile in LABEL=PATH form; repeat for each weight",
    )
    parser.add_argument("--detail-profile", required=True)
    parser.add_argument(
        "--rank-profile",
        help="Profile whose leading models define the rank-sensitivity roster",
    )
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument(
        "--rank-top",
        type=int,
        default=10,
        help="Number of models in the rank-sensitivity roster (default: 10)",
    )
    parser.add_argument(
        "--detail-top",
        type=int,
        default=5,
        help="Number of models expanded in detail (default: 5)",
    )
    parser.add_argument(
        "--top",
        type=int,
        help="Compatibility shortcut: set both --rank-top and --detail-top",
    )
    args = parser.parse_args()
    if len(args.profile) < 2:
        parser.error("provide at least two --profile arguments")
    rank_top = args.top if args.top is not None else args.rank_top
    detail_top = args.top if args.top is not None else args.detail_top
    if rank_top < 1:
        parser.error("--rank-top must be positive")
    if detail_top < 1:
        parser.error("--detail-top must be positive")
    labels = [label for label, _ in args.profile]
    if len(labels) != len(set(labels)):
        parser.error("profile labels must be unique")

    profiles = [
        (label, path, read_object(path))
        for label, path in args.profile
    ]
    rank_profile = args.rank_profile or args.detail_profile
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        render(
            profiles,
            rank_top,
            rank_profile,
            detail_top,
            args.detail_profile,
        ),
        encoding="utf-8",
    )
    print(f"wrote comparison report to {args.output}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        raise SystemExit(f"error: {exc}")
