#!/usr/bin/env python3
"""Validate and tally constrained topic-form selections from an OpenRouter run."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from openrouter_transport import safe_slug


GROUP_HEADING_RE = re.compile(r"(?m)^### Candidate group ([A-Z]+)\s*$")
SELECTION_RE = re.compile(r"(?m)^\s*([A-Z]+)\.\s+(.+?)\s*$")


def read_object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def parse_prompt_groups(text: str) -> list[dict[str, Any]]:
    matches = list(GROUP_HEADING_RE.finditer(text))
    if not matches:
        raise ValueError("prompt contains no candidate groups")
    groups = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = text[match.end():end]
        body = re.split(r"(?m)^## Selection rules\s*$", body, maxsplit=1)[0]
        options = [
            option.strip()
            for option in re.findall(r"(?m)^-\s+(.+?)\s*$", body)
        ]
        if not options:
            raise ValueError(f"candidate group {match.group(1)} has no options")
        if len(options) != len(set(options)):
            raise ValueError(f"candidate group {match.group(1)} has duplicate options")
        groups.append({"group": match.group(1), "options": options})
    return groups


def clean_selection(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] == "`":
        value = value[1:-1].strip()
    return value


def parse_response_selections(text: str) -> dict[str, list[str]]:
    selections: dict[str, list[str]] = defaultdict(list)
    for group, value in SELECTION_RE.findall(text):
        selections[group].append(clean_selection(value))
    return dict(selections)


def ranking_positions(path: Path) -> dict[str, float]:
    source = read_object(path)
    scores = source.get("model_scores")
    if not isinstance(scores, list):
        raise ValueError(f"{path} has no model_scores array")
    positions = {}
    for item in scores:
        if not isinstance(item, dict):
            raise ValueError(f"{path}: model_scores entries must be objects")
        model = item.get("model")
        rank = item.get("rank")
        if not isinstance(model, str) or not isinstance(rank, (int, float)):
            raise ValueError(f"{path}: every model score needs model and numeric rank")
        positions[model] = float(rank)
    return positions


def markdown_report(analysis: dict[str, Any]) -> str:
    summary = analysis["summary"]
    lines = [
        f"# Topic-form selection analysis: {analysis['output_prefix']}",
        "",
        "## Summary",
        "",
        f"- Responses: {summary['responses']}.",
        (
            f"- Fully conforming responses: {summary['fully_conforming_responses']}; "
            f"responses with one or more selection errors: "
            f"{summary['responses_with_selection_errors']}."
        ),
        (
            f"- Valid exact selections: {summary['valid_selections']} of "
            f"{summary['expected_selections']}; invalid or missing selections: "
            f"{summary['invalid_or_missing_selections']}."
        ),
        (
            f"- Weighted voting formula: `{analysis['weighting']['formula']}`. "
            "Only exact options permitted in the corresponding group receive "
            "raw or weighted vote credit."
        ),
        "",
        "## Model validation and weights",
        "",
        "| Model | Ranks | Average | Weight | Valid | Selection issues | Runner status |",
        "|---|---:|---:|---:|---:|---|---|",
    ]
    for model in analysis["models"]:
        rank_text = " / ".join(f"{value:g}" for value in model["ranks"])
        issues = "; ".join(model["issues"]) or "—"
        lines.append(
            f"| `{model['model']}` | {rank_text} | {model['average_rank']:.2f} | "
            f"{model['weight']:.2f} | {model['valid_selection_count']}/"
            f"{analysis['group_count']} | {issues} | {model['runner_status']} |"
        )

    lines += ["", "## Vote tallies", ""]
    for group in analysis["groups"]:
        lines += [
            f"### Group {group['group']}",
            "",
            (
                f"Valid ballots: {group['valid_ballots']}/{summary['responses']}; "
                f"valid-ballot weight: {group['valid_ballot_weight']:.2f}."
            ),
            "",
            "| Option | Votes | Raw share | Weighted points | Weighted share |",
            "|---|---:|---:|---:|---:|",
        ]
        for option in group["options"]:
            lines.append(
                f"| {option['option']} | {option['votes']} | "
                f"{option['raw_share']:.1%} | {option['weighted_points']:.2f} | "
                f"{option['weighted_share']:.1%} |"
            )
        if group["invalid_selections"]:
            lines += ["", "Invalid or missing responses:", ""]
            lines.extend(f"- {value}" for value in group["invalid_selections"])
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--prompt-file", required=True, type=Path)
    parser.add_argument(
        "--ranking",
        required=True,
        action="append",
        type=Path,
        help="Score JSON supplying model ranks; repeat to average rankings",
    )
    parser.add_argument(
        "--rank-weight-base",
        required=True,
        type=float,
        help="Vote weight is this value minus the model's average rank",
    )
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--output-report", required=True, type=Path)
    args = parser.parse_args()

    manifest = read_object(args.manifest)
    models = manifest.get("models")
    output_prefix = manifest.get("output_prefix")
    if not isinstance(models, list) or not all(isinstance(model, str) for model in models):
        raise ValueError("manifest has no valid models array")
    if not isinstance(output_prefix, str):
        raise ValueError("manifest has no output_prefix")

    groups = parse_prompt_groups(args.prompt_file.read_text(encoding="utf-8"))
    group_options = {group["group"]: group["options"] for group in groups}
    ranking_maps = [ranking_positions(path) for path in args.ranking]
    response_dir = args.manifest.parent

    model_rows = []
    selection_rows = []
    for model in models:
        ranks = []
        for path, positions in zip(args.ranking, ranking_maps, strict=True):
            if model not in positions:
                raise ValueError(f"{model} is missing from ranking {path}")
            ranks.append(positions[model])
        average_rank = sum(ranks) / len(ranks)
        weight = max(0.0, args.rank_weight_base - average_rank)
        stem = f"{output_prefix}--{safe_slug(model)}"
        response_path = response_dir / f"{stem}--response.md"
        metadata_path = response_dir / f"{stem}--metadata.json"
        response = response_path.read_text(encoding="utf-8")
        metadata = read_object(metadata_path)
        parsed = parse_response_selections(response)
        issues = []
        valid_count = 0
        for group in groups:
            letter = group["group"]
            values = parsed.get(letter, [])
            if not values:
                status = "missing"
                selected = None
                issues.append(f"{letter}: missing")
            elif len(values) > 1:
                status = "duplicate"
                selected = values
                issues.append(f"{letter}: multiple responses")
            elif values[0] not in group_options[letter]:
                status = "invalid_option"
                selected = values[0]
                issues.append(f"{letter}: invalid `{values[0]}`")
            else:
                status = "valid"
                selected = values[0]
                valid_count += 1
            selection_rows.append({
                "model": model,
                "group": letter,
                "selected": selected,
                "status": status,
                "weight": round(weight, 6),
            })
        unexpected_groups = sorted(set(parsed) - set(group_options))
        issues.extend(f"{letter}: unexpected group" for letter in unexpected_groups)
        model_rows.append({
            "model": model,
            "ranks": ranks,
            "average_rank": round(average_rank, 6),
            "weight": round(weight, 6),
            "valid_selection_count": valid_count,
            "fully_conforming": not issues,
            "issues": issues,
            "runner_status": metadata.get("status", "unknown"),
            "runner_validation_errors": metadata.get("validation", {}).get("errors", []),
            "response_file": str(response_path),
            "metadata_file": str(metadata_path),
        })

    tallies = []
    for group in groups:
        letter = group["group"]
        rows = [row for row in selection_rows if row["group"] == letter]
        valid = [row for row in rows if row["status"] == "valid"]
        raw_counts = Counter(row["selected"] for row in valid)
        weighted_counts: dict[str, float] = defaultdict(float)
        for row in valid:
            weighted_counts[str(row["selected"])] += row["weight"]
        valid_weight = sum(row["weight"] for row in valid)
        options = []
        for option in group["options"]:
            votes = raw_counts[option]
            weighted_points = weighted_counts[option]
            options.append({
                "option": option,
                "votes": votes,
                "raw_share": round(votes / len(valid), 6) if valid else 0.0,
                "weighted_points": round(weighted_points, 6),
                "weighted_share": round(weighted_points / valid_weight, 6) if valid_weight else 0.0,
            })
        options.sort(key=lambda item: (-item["weighted_points"], -item["votes"], item["option"].casefold()))
        invalid_selections = []
        for row in rows:
            if row["status"] == "valid":
                continue
            selected = row["selected"]
            rendered = "missing response" if selected is None else f"`{selected}`"
            invalid_selections.append(f"`{row['model']}` — {row['status']}: {rendered}")
        tallies.append({
            "group": letter,
            "valid_ballots": len(valid),
            "valid_ballot_weight": round(valid_weight, 6),
            "options": options,
            "invalid_selections": invalid_selections,
        })

    valid_total = sum(model["valid_selection_count"] for model in model_rows)
    expected_total = len(models) * len(groups)
    analysis = {
        "schema_version": 1,
        "output_prefix": output_prefix,
        "manifest": str(args.manifest),
        "prompt_file": str(args.prompt_file),
        "group_count": len(groups),
        "weighting": {
            "ranking_files": [str(path) for path in args.ranking],
            "rank_weight_base": args.rank_weight_base,
            "formula": f"weight = max(0, {args.rank_weight_base:g} - average rank)",
        },
        "summary": {
            "responses": len(models),
            "fully_conforming_responses": sum(model["fully_conforming"] for model in model_rows),
            "responses_with_selection_errors": sum(not model["fully_conforming"] for model in model_rows),
            "expected_selections": expected_total,
            "valid_selections": valid_total,
            "invalid_or_missing_selections": expected_total - valid_total,
        },
        "models": model_rows,
        "selections": selection_rows,
        "groups": tallies,
    }
    write_json(args.output_json, analysis)
    args.output_report.parent.mkdir(parents=True, exist_ok=True)
    args.output_report.write_text(markdown_report(analysis) + "\n", encoding="utf-8")
    print(
        f"wrote {len(groups)} group tallies from {len(models)} responses "
        f"({valid_total}/{expected_total} valid selections)"
    )
    print(f"json: {args.output_json}")
    print(f"report: {args.output_report}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2)
