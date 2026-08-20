#!/usr/bin/env python3
"""Render several topic-cluster outputs as a manual-review worksheet."""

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
    except FileNotFoundError:
        die(f"file not found: {path}")
    except json.JSONDecodeError as exc:
        die(f"invalid JSON in {path}: {exc}")
    if not isinstance(value, dict):
        die(f"{path} must contain a JSON object")
    return value


def parse_cluster_spec(value: str) -> tuple[float, Path]:
    threshold_text, separator, path_text = value.partition("=")
    if not separator or not path_text:
        raise argparse.ArgumentTypeError(
            "--cluster must use THRESHOLD=PATH"
        )
    try:
        threshold = float(threshold_text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            f"invalid cluster threshold: {threshold_text!r}"
        ) from exc
    if not 0 < threshold < 1:
        raise argparse.ArgumentTypeError(
            "cluster threshold must be between 0 and 1"
        )
    return threshold, Path(path_text)


def markdown_text(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")


def cluster_code(threshold: float, cluster: dict[str, Any]) -> str:
    cluster_id = str(cluster["cluster_id"]).removeprefix("cluster_")
    return f"{threshold:.2f}/C{cluster_id}"


def member_ids(cluster: dict[str, Any]) -> frozenset[str]:
    return frozenset(
        str(member["normalized"]) for member in cluster["members"]
    )


def validate_run(
    threshold: float,
    path: Path,
    data: dict[str, Any],
) -> None:
    method = data.get("method")
    clusters = data.get("clusters")
    if not isinstance(method, dict) or not isinstance(clusters, list):
        die(f"{path}: missing method or clusters")
    actual_threshold = method.get("distance_threshold")
    if (
        not isinstance(actual_threshold, (int, float))
        or abs(float(actual_threshold) - threshold) > 1e-9
    ):
        die(
            f"{path}: recorded threshold {actual_threshold!r} does not "
            f"match {threshold:.2f}"
        )
    for cluster in clusters:
        if (
            not isinstance(cluster, dict)
            or not isinstance(cluster.get("cluster_id"), str)
            or not isinstance(cluster.get("members"), list)
        ):
            die(f"{path}: malformed cluster")


def all_members(data: dict[str, Any]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for cluster in data["clusters"]:
        for member in cluster["members"]:
            normalized = member.get("normalized")
            if not isinstance(normalized, str) or not normalized:
                die("cluster member is missing its normalized label")
            if normalized in result:
                die(f"duplicate normalized label in clustering: {normalized}")
            result[normalized] = member
    return result


def render_member(member: dict[str, Any]) -> list[str]:
    response_ids = member.get("response_ids", [])
    support = len(response_ids) if isinstance(response_ids, list) else 0
    occurrences = member.get("occurrences")
    support_text = f"{support} report{'s' if support != 1 else ''}"
    if isinstance(occurrences, int) and occurrences != support:
        support_text += f", {occurrences} mentions"
    lines = [
        f"- `{markdown_text(str(member['text']))}` — {support_text}",
    ]
    variants = member.get("variants")
    if isinstance(variants, list) and (
        len(variants) > 1
        or (
            variants
            and isinstance(variants[0], dict)
            and variants[0].get("text") != member.get("text")
        )
    ):
        rendered_variants = []
        for variant in variants:
            if not isinstance(variant, dict):
                continue
            rendered_variants.append(
                f"`{markdown_text(str(variant.get('text', '')))}"
                f"` ×{variant.get('occurrences', '?')}"
            )
        if rendered_variants:
            lines.append(
                "  - Preserved variants: " + "; ".join(rendered_variants)
            )
    return lines


def render_proposal(
    threshold: float,
    cluster: dict[str, Any],
    previous_origins: list[str] | None,
) -> list[str]:
    code = cluster_code(threshold, cluster)
    member_count = len(cluster["members"])
    response_support = cluster.get("response_support", "?")
    lines = [
        f"### `{code}` — {member_count} labels, "
        f"{response_support} supporting "
        f"report{'s' if response_support != 1 else ''}",
        "",
    ]
    if previous_origins is not None:
        lines += [
            "New merge of: "
            + ", ".join(f"`{origin}`" for origin in previous_origins)
            + ".",
            "",
        ]
    similarity = cluster.get("pairwise_cosine_similarity")
    if isinstance(similarity, dict):
        lines += [
            (
                "Complete-link pairwise cosine similarity: "
                f"minimum **{similarity.get('minimum', '?')}**, "
                f"average {similarity.get('average', '?')}, "
                f"maximum {similarity.get('maximum', '?')}."
            ),
            "",
        ]
    for member in cluster["members"]:
        lines.extend(render_member(member))
    lines += [
        "",
        "- Review decision: [ ] adopt  [ ] split  [ ] defer",
        "- Notes:",
        "",
    ]
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cluster",
        action="append",
        required=True,
        type=parse_cluster_spec,
        help="Cluster artifact as THRESHOLD=PATH; repeat in ascending order",
    )
    parser.add_argument("--title", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    specs = sorted(args.cluster, key=lambda item: item[0])
    thresholds = [threshold for threshold, _ in specs]
    if len(set(thresholds)) != len(thresholds):
        die("cluster thresholds must be unique")
    if len(specs) < 2:
        die("provide at least two --cluster artifacts")

    runs: list[tuple[float, Path, dict[str, Any]]] = []
    expected_labels: set[str] | None = None
    expected_model: str | None = None
    expected_input: str | None = None
    for threshold, path in specs:
        data = read_object(path)
        validate_run(threshold, path, data)
        members = all_members(data)
        labels = set(members)
        model = str(data["method"].get("embedding_model", "unknown"))
        source_input = str(data.get("input", "unknown"))
        if expected_labels is None:
            expected_labels = labels
            expected_model = model
            expected_input = source_input
        else:
            if labels != expected_labels:
                die(f"{path}: label inventory differs from the first run")
            if model != expected_model:
                die(f"{path}: embedding model differs from the first run")
            if source_input != expected_input:
                die(f"{path}: input differs from the first run")
        runs.append((threshold, path, data))

    assert expected_labels is not None
    base_members = all_members(runs[0][2])
    candidate_input = {}
    candidate_input_path = Path(expected_input or "")
    if candidate_input_path.is_file():
        candidate_input = read_object(candidate_input_path)
    candidate_records = candidate_input.get("records", [])
    if not isinstance(candidate_records, list):
        candidate_records = []
    model_filter = candidate_input.get("model_filter", [])
    if not isinstance(model_filter, list):
        model_filter = []
    lines = [
        f"# {args.title}",
        "",
        "Generated entirely with local embeddings and deterministic report "
        "rendering; no LLM was used.",
        "",
        "## Scope",
        "",
        f"- Candidate-set input: `{markdown_text(expected_input or '')}`",
        (
            f"- Candidate reports: **{candidate_input.get('response_count', '?')}**; "
            "reports with a parsed candidate section: "
            f"**{candidate_input.get('candidate_section_count', '?')}**"
        ),
        f"- Embedding model: `{markdown_text(expected_model or '')}`",
        (
            "- Clustering: agglomerative complete linkage over cosine "
            "distance"
        ),
        f"- Cluster-normalized labels: **{len(expected_labels)}**",
        (
            "- These are similarity proposals for human review, not semantic "
            "family assignments or canonical topics."
        ),
        "",
        "The clusterer lowercases labels, normalizes whitespace, and removes "
        "non-alphanumeric punctuation before bundling exact forms.",
        "Raw variants remain preserved below and in the JSON artifacts.",
        "",
    ]
    if model_filter:
        records_by_model = {
            str(record.get("model")): record
            for record in candidate_records
            if isinstance(record, dict)
        }
        lines += [
            "## Included model subset",
            "",
            (
                "The report is restricted to these exact model IDs, in the "
                "requested roster order."
            ),
            "",
            "| Model | Response status | Candidate topics |",
            "|---|---|---:|",
        ]
        for model in model_filter:
            record = records_by_model.get(str(model), {})
            topics = record.get("candidate_topics", [])
            topic_count = len(topics) if isinstance(topics, list) else 0
            lines.append(
                f"| `{markdown_text(str(model))}` | "
                f"{markdown_text(str(record.get('response_status', 'missing')))} "
                f"| {topic_count} |"
            )
        needs_review = [
            record
            for record in records_by_model.values()
            if record.get("response_status") == "needs_review"
        ]
        if needs_review:
            missing_sections = sorted(
                {
                    str(section)
                    for record in needs_review
                    for section in record.get(
                        "validation_missing_sections", []
                    )
                }
            )
            lines += [
                "",
                (
                    f"The {len(needs_review)} `needs_review` "
                    f"report{'s were' if len(needs_review) != 1 else ' was'} "
                    "included because each candidate-set section parsed "
                    "successfully."
                ),
            ]
            if missing_sections:
                lines.append(
                    "Their recorded missing required sections were outside "
                    "the candidate set: "
                    + ", ".join(
                        f"`{markdown_text(section)}`"
                        for section in missing_sections
                    )
                    + "."
                )
        lines.append("")
    lines += [
        "## Threshold summary",
        "",
        "| Distance | Total groups | Multi-label proposals | Labels in proposals | Singletons |",
        "|---:|---:|---:|---:|---:|",
    ]

    cluster_maps: list[
        tuple[
            float,
            dict[frozenset[str], tuple[str, dict[str, Any]]],
            dict[str, tuple[str, bool]],
        ]
    ] = []
    for threshold, _, data in runs:
        by_members: dict[
            frozenset[str], tuple[str, dict[str, Any]]
        ] = {}
        by_label: dict[str, tuple[str, bool]] = {}
        multi = 0
        labels_in_multi = 0
        for cluster in data["clusters"]:
            ids = member_ids(cluster)
            code = cluster_code(threshold, cluster)
            by_members[ids] = (code, cluster)
            is_multi = len(ids) > 1
            if is_multi:
                multi += 1
                labels_in_multi += len(ids)
            for label in ids:
                by_label[label] = (code, is_multi)
        cluster_maps.append((threshold, by_members, by_label))
        lines.append(
            f"| {threshold:.2f} | {len(data['clusters'])} | {multi} | "
            f"{labels_in_multi} | {len(data['clusters']) - multi} |"
        )

    lines += [
        "",
        "## Review guidance",
        "",
        "- Start with 0.20. These are the strictest proposals.",
        (
            "- At each looser threshold, only newly introduced merges are "
            "shown; unchanged groups are not repeated."
        ),
        (
            "- Shared wording can dominate embeddings. In particular, labels "
            "containing the same explanatory boilerplate may cluster despite "
            "naming different concepts."
        ),
        (
            "- Complete linkage means every pair in a cluster must remain "
            "within the selected distance, but this is still lexical-semantic "
            "similarity rather than passage-aware equivalence."
        ),
        "",
    ]

    for run_index, (threshold, _, data) in enumerate(runs):
        if run_index == 0:
            proposals = [
                (cluster, None)
                for cluster in data["clusters"]
                if len(cluster["members"]) > 1
            ]
            heading = f"Strict proposals at {threshold:.2f}"
        else:
            previous_threshold, previous_by_members, _ = cluster_maps[
                run_index - 1
            ]
            proposals = []
            for cluster in data["clusters"]:
                ids = member_ids(cluster)
                if len(ids) < 2 or ids in previous_by_members:
                    continue
                origins = [
                    code
                    for previous_ids, (code, _) in previous_by_members.items()
                    if previous_ids.issubset(ids)
                ]
                origins.sort()
                proposals.append((cluster, origins))
            heading = (
                f"New merges at {threshold:.2f} "
                f"(relative to {previous_threshold:.2f})"
            )
        lines += [
            f"## {heading}",
            "",
        ]
        if not proposals:
            lines += ["No new multi-label merges.", ""]
        for cluster, origins in proposals:
            lines.extend(render_proposal(threshold, cluster, origins))

    variant_members = [
        member
        for member in base_members.values()
        if isinstance(member.get("variants"), list)
        and len(member["variants"]) > 1
    ]
    lines += [
        "## Preserved mechanical variants",
        "",
    ]
    if not variant_members:
        lines += ["No bundle contains multiple preserved raw variants.", ""]
    else:
        for member in sorted(
            variant_members,
            key=lambda value: str(value["text"]).casefold(),
        ):
            rendered_variants = "; ".join(
                f"`{markdown_text(str(variant.get('text', '')))}"
                f"` ×{variant.get('occurrences', '?')}"
                for variant in member["variants"]
                if isinstance(variant, dict)
            )
            lines.append(
                f"- `{markdown_text(str(member['text']))}`: "
                f"{rendered_variants}"
            )
        lines.append("")

    lines += [
        "## Complete label inventory",
        "",
        (
            "`single` means the label is not joined to another label at that "
            "threshold. Cluster codes refer to the proposal sections above."
        ),
        (
            "Unchanged clusters may retain different numeric codes in later "
            "runs because each JSON file is independently ordered."
        ),
        "",
        "| Representative label | Report support | "
        + " | ".join(f"{threshold:.2f}" for threshold in thresholds)
        + " |",
        "|---|---:|" + "|".join("---:" for _ in thresholds) + "|",
    ]

    sorted_members = sorted(
        base_members.values(),
        key=lambda member: (
            -len(member.get("response_ids", [])),
            str(member.get("text", "")).casefold(),
        ),
    )
    for member in sorted_members:
        normalized = str(member["normalized"])
        label_text = f"`{markdown_text(str(member['text']))}`"
        support = len(member.get("response_ids", []))
        cells = []
        for _, _, by_label in cluster_maps:
            code, is_multi = by_label[normalized]
            cells.append(f"`{code}`" if is_multi else "single")
        lines.append(
            f"| {label_text} | {support} | " + " | ".join(cells) + " |"
        )

    lines += [
        "",
        "## Source artifacts",
        "",
    ]
    for threshold, path, _ in runs:
        lines.append(f"- {threshold:.2f}: `{markdown_text(str(path))}`")
    lines += [
        "",
        (
            "Generated at "
            + dt.datetime.now(dt.timezone.utc).isoformat()
            + "."
        ),
        "",
    ]

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote manual cluster review to {args.output}")


if __name__ == "__main__":
    main()
