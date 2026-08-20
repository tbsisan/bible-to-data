#!/usr/bin/env python3
"""Build a canonical-topic synthesis prompt from a passage and clusters."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


NONE_OF_THE_ABOVE = "None of the Above"
MINOR_TITLE_WORDS = {
    "a",
    "an",
    "and",
    "as",
    "at",
    "but",
    "by",
    "for",
    "from",
    "in",
    "nor",
    "of",
    "on",
    "or",
    "per",
    "the",
    "to",
    "via",
    "vs",
    "with",
}


def read_object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def metadata_value(text: str, key: str) -> str:
    match = re.search(rf"(?m)^{re.escape(key)}:\s*(.+?)\s*$", text)
    if not match:
        raise ValueError(f"source envelope is missing {key!r}")
    return match.group(1)


def markdown_section(text: str, heading: str) -> str:
    match = re.search(
        rf"(?ms)^##\s+{re.escape(heading)}\s*$\n(.*?)(?=^##\s+|\Z)",
        text,
    )
    if not match:
        raise ValueError(f"source envelope is missing section {heading!r}")
    return match.group(1).strip()


def letter_label(index: int) -> str:
    result = ""
    value = index + 1
    while value:
        value, remainder = divmod(value - 1, 26)
        result = chr(65 + remainder) + result
    return result


def cluster_topics(cluster: dict[str, Any]) -> list[str]:
    members = cluster.get("members")
    if not isinstance(members, list) or not members:
        raise ValueError("every cluster must contain at least one member")
    topics = []
    for member in members:
        if not isinstance(member, dict):
            raise ValueError("cluster members must be objects")
        topic = member.get("text")
        if not isinstance(topic, str) or not topic.strip():
            raise ValueError("every cluster member must contain topic text")
        topics.append(topic.strip())
    return topics


def normalize_option_style(value: str) -> str:
    """Apply display-only title capitalization and slash spacing."""
    value = re.sub(r"\s*/\s*", " / ", value)
    value = re.sub(r"\s+", " ", value).strip()

    def normalize_word(match: re.Match[str]) -> str:
        word = match.group(0)
        if len(word) > 1 and word.isupper():
            return word
        if word.casefold() in MINOR_TITLE_WORDS:
            return word.lower()
        return word[:1].upper() + word[1:].lower()

    return re.sub(r"[A-Za-z]+(?:['’][A-Za-z]+)?", normalize_word, value)


def displayed_cluster_topics(
    cluster: dict[str, Any],
    *,
    normalize_style: bool,
) -> list[str]:
    topics = cluster_topics(cluster)
    if normalize_style:
        topics = [normalize_option_style(topic) for topic in topics]
    if len(set(topics)) != len(topics):
        raise ValueError(
            "option-style normalization produced duplicate labels in a group"
        )
    return topics


def render(source_text: str, cluster_data: dict[str, Any]) -> str:
    reference = metadata_value(source_text, "reference")
    translation = metadata_value(source_text, "translation")
    passage = markdown_section(source_text, "Source text")
    context = markdown_section(source_text, "Context explainer")

    method = cluster_data.get("method")
    if not isinstance(method, dict):
        raise ValueError("cluster artifact is missing its method object")
    threshold = method.get("distance_threshold")
    if not isinstance(threshold, (int, float)):
        raise ValueError("cluster artifact is missing its distance threshold")
    clusters = cluster_data.get("clusters")
    if not isinstance(clusters, list) or not clusters:
        raise ValueError("cluster artifact contains no clusters")

    lines = [
        f"# Canonical topic synthesis for {reference}",
        "",
        "## Task",
        "",
        (
            f"Determine the best canonical set of topics actually mentioned "
            f"or expressed in {reference}."
        ),
        (
            "Use the passage as primary evidence. The candidate groups are "
            "fallible similarity proposals derived from earlier model "
            "outputs; they are not votes, reference authorities, or approved "
            "semantic families."
        ),
        "",
        f"## Source passage ({translation})",
        "",
        passage,
        "",
        "## Context explainer",
        "",
        context,
        "",
        f"## Candidate similarity groups at distance {float(threshold):.2f}",
        "",
        (
            "Only candidate topic wording is shown. No model identities, "
            "occurrence counts, support totals, similarity scores, or "
            "validation metadata are supplied."
        ),
        (
            "Every prior candidate is represented, including candidates that "
            "formed a singleton group. Group membership is only a suggestion: "
            "split, merge across groups, rename, or discard candidates when "
            "the passage warrants it."
        ),
        "",
    ]
    for index, cluster in enumerate(clusters):
        lines += [
            f"### Candidate group {letter_label(index)}",
            "",
        ]
        lines.extend(f"- {topic}" for topic in cluster_topics(cluster))
        lines.append("")

    lines += [
        "## Decision rules",
        "",
        (
            "1. Treat the source passage as decisive. The context explainer "
            "may clarify the setting but must not be used to invent topics."
        ),
        (
            "2. Decide both which concepts make the canonical set and the "
            "best canonical wording for each included concept."
        ),
        (
            "3. Merge only genuine paraphrases or labels for the same semantic "
            "topic. A candidate group is not proof that its members belong "
            "together."
        ),
        (
            "4. Keep meaningfully distinct concepts separate. Do not merge "
            "topics merely because they occur close together or share a "
            "speaker, participant, object, action, result, or scenario."
        ),
        (
            "5. Split compound candidates when they contain distinct topics. "
            "A compound label does not establish that its components should "
            "remain merged."
        ),
        (
            "6. Balance concision with passage specificity. Prefer short, "
            "self-contained labels, but not labels so broad that the "
            "passage's distinctive meaning is lost."
        ),
        (
            "7. Exclude mere participants, objects, settings, applications, "
            "consequences, broad theological umbrellas, and unsupported "
            "inferences unless the passage genuinely treats them as topics."
        ),
        (
            "8. Do not infer popularity or reliability from group order, "
            "group size, repetition, or the presence of a singleton."
        ),
        "",
        "## Required response structure",
        "",
        "## Authoritative canonical topics",
        "",
        (
            "Give a numbered list. Begin each item with only the canonical "
            "topic label in bold, followed by an em dash and one short "
            "sentence explaining why it belongs."
        ),
        (
            "Example: `1. **Seeking God** — The passage explicitly commands "
            "its hearers to seek YHWH.`"
        ),
        "",
        "## Consolidation note",
        "",
        (
            "Briefly identify the most consequential merges, splits, "
            "renamings, and exclusions. Explicitly flag any boundary that "
            "remains genuinely uncertain."
        ),
        "",
    ]
    return "\n".join(lines)


def render_form_selection(
    source_text: str,
    cluster_data: dict[str, Any],
    *,
    allow_none_of_the_above: bool = False,
    allow_none_for_singletons: bool = False,
    normalize_options: bool = False,
    prefer_none_for_cross_group_overlap: bool = False,
    cross_group_overlap_standard: str = "substantially-similar",
) -> str:
    reference = metadata_value(source_text, "reference")
    translation = metadata_value(source_text, "translation")
    passage = markdown_section(source_text, "Source text")
    context = markdown_section(source_text, "Context explainer")

    method = cluster_data.get("method")
    if not isinstance(method, dict):
        raise ValueError("cluster artifact is missing its method object")
    threshold = method.get("distance_threshold")
    if not isinstance(threshold, (int, float)):
        raise ValueError("cluster artifact is missing its distance threshold")
    clusters = cluster_data.get("clusters")
    if not isinstance(clusters, list) or not clusters:
        raise ValueError("cluster artifact contains no clusters")
    multi_clusters = [
        cluster
        for cluster in clusters
        if len(cluster_topics(cluster)) > 1
    ]
    if not multi_clusters:
        raise ValueError("cluster artifact contains no multi-topic groups")
    if cross_group_overlap_standard not in {
        "substantially-similar",
        "nearly-the-same",
    }:
        raise ValueError(
            "unsupported cross-group overlap standard: "
            f"{cross_group_overlap_standard}"
        )
    use_tight_overlap_standard = (
        cross_group_overlap_standard == "nearly-the-same"
    )
    candidate_clusters = (
        clusters if allow_none_for_singletons else multi_clusters
    )

    lines = [
        f"# Canonical topic-form selection for {reference}",
        "",
        "## Task",
        "",
        (
            "For each candidate group below, select exactly one listed "
            "response. For a multi-topic group, choose one of its topic "
            "labels. For a singleton group, choose its sole topic label or "
            f"`{NONE_OF_THE_ABOVE}` to skip that proposed topic."
            if allow_none_for_singletons
            else
            "For each candidate group below, select exactly one of its listed "
            "topic labels as the best canonical form for this passage."
            if not allow_none_of_the_above
            else
            "For each candidate group below, either select one of its listed "
            "topic labels as the best canonical form for this passage or "
            f"select `{NONE_OF_THE_ABOVE}`."
        ),
        (
            "This is a constrained topic-form experiment. The abstention "
            "option appears only for singleton groups, where it permits "
            "rejection of the proposed topic; it does not permit a new topic "
            "formulation."
            if allow_none_for_singletons
            else
            "This is a constrained wording-selection experiment, not a vote "
            "on whether the cluster is semantically correct or whether its "
            "underlying topic belongs in a final canonical set."
            if not allow_none_of_the_above
            else
            "This is a constrained topic-form and cross-group deduplication "
            "experiment. The abstention option permits rejection of a whole "
            "group or a redundant group but does not permit a new topic "
            "formulation."
            if prefer_none_for_cross_group_overlap
            else
            "This is a constrained topic-form experiment. The abstention "
            "option permits rejection of a whole group but does not permit "
            "a new topic formulation."
        ),
        "",
        f"## Source passage ({translation})",
        "",
        passage,
        "",
        "## Context explainer",
        "",
        context,
        "",
        (
            f"## {'Candidate' if allow_none_for_singletons else 'Multi-topic candidate'} groups at distance "
            f"{float(threshold):.2f}"
        ),
        "",
        (
            "Every group is included. Multi-topic groups are forced-choice; "
            "only singleton groups include an explicit abstention response. "
            "No model identities, occurrence counts, support totals, "
            "similarity scores, or validation metadata are supplied."
            if allow_none_for_singletons
            else
            "Singleton groups are intentionally omitted. No model identities, "
            "occurrence counts, support totals, similarity scores, or "
            "validation metadata are supplied."
        ),
    ]
    if normalize_options:
        lines += [
            (
                "Candidate capitalization and slash spacing have been "
                "mechanically normalized for consistent presentation; this "
                "does not imply any semantic merge or rewrite."
            ),
        ]
    if allow_none_of_the_above or allow_none_for_singletons:
        lines += [
            (
                f"`{NONE_OF_THE_ABOVE}` is a special abstention response, "
                "not a candidate topic label."
                if not allow_none_for_singletons
                else
                f"`{NONE_OF_THE_ABOVE}` is a special abstention response "
                "available only for singleton groups, not a candidate topic "
                "label."
            ),
        ]
    if prefer_none_for_cross_group_overlap:
        lines += [
            (
                "Review all candidate groups together before answering. A "
                "label retained in one group may make a group covering nearly "
                "the same underlying topic redundant."
                if use_tight_overlap_standard
                else
                "Review all candidate groups together before answering. A "
                "label retained in one group may make a substantially "
                "equivalent group redundant."
            ),
        ]
    lines.append("")

    for index, cluster in enumerate(candidate_clusters):
        lines += [
            f"### Candidate group {letter_label(index)}",
            "",
        ]
        topics = displayed_cluster_topics(
            cluster,
            normalize_style=normalize_options,
        )
        lines.extend(f"- {topic}" for topic in topics)
        if allow_none_of_the_above or (
            allow_none_for_singletons and len(topics) == 1
        ):
            lines.append(f"- {NONE_OF_THE_ABOVE}")
        lines.append("")

    lines += ["## Selection rules", ""]
    if allow_none_for_singletons:
        lines += [
            (
                "1. Respond to every candidate group and select exactly one "
                "listed response; never silently omit a group."
            ),
            (
                "2. For every multi-topic group, select exactly one topic "
                "label. Abstention is not available in these groups."
            ),
            (
                "3. For every singleton group, select either its sole topic "
                f"label or `{NONE_OF_THE_ABOVE}`. Use the abstention only when "
                "the singleton topic should not be included for this passage."
            ),
            (
                f"4. Do not select `{NONE_OF_THE_ABOVE}` merely because you "
                "would prefer a minor stylistic variation. New formulations "
                "are prohibited in this experiment."
            ),
            (
                "5. Copy the selected response exactly, character for "
                "character, apart from surrounding Markdown backticks."
            ),
            (
                "6. Do not invent, rewrite, combine, expand, shorten, "
                "pluralize, or otherwise alter any label."
            ),
            (
                "7. Do not select a label from another group and do not "
                "merge or split groups."
            ),
            (
                "8. Use the source passage to decide which available wording "
                "most faithfully and concisely names what the passage "
                "expresses."
            ),
            (
                "9. Group membership is an experimental constraint, not "
                "proof that every listed label is a true synonym."
            ),
        ]
    elif allow_none_of_the_above:
        abstention_rules = [
            (
                "1. Respond to every candidate group. Select exactly one "
                f"candidate label or `{NONE_OF_THE_ABOVE}`; never silently "
                "omit a group."
            ),
        ]
        if prefer_none_for_cross_group_overlap:
            abstention_rules += [
                (
                    "2. Review the groups as one candidate set. When two or "
                    "more groups express nearly the same underlying topic, "
                    f"favor `{NONE_OF_THE_ABOVE}` in every redundant group and "
                    "retain the topic in only one group."
                    if use_tight_overlap_standard
                    else
                    "2. Review the groups as one candidate set. When two or "
                    "more groups express substantially the same underlying "
                    f"topic, favor `{NONE_OF_THE_ABOVE}` in every redundant "
                    "group and retain the topic in only one group."
                ),
                (
                    "3. Among groups expressing nearly the same underlying "
                    "topic, retain the group containing the available label "
                    "that most faithfully, specifically, and concisely names "
                    "the topic. Do not use group order to decide."
                    if use_tight_overlap_standard
                    else
                    "3. Among substantially equivalent groups, retain the "
                    "group containing the available label that most "
                    "faithfully, specifically, and concisely names the topic. "
                    "Do not use group order to decide."
                ),
                (
                    "4. Keep meaningfully distinct concepts in separate "
                    "groups. Do not treat groups as redundant merely because "
                    "their concepts occur close together or share a speaker, "
                    "participant, object, action, result, or scenario."
                ),
                (
                    f"5. Otherwise select `{NONE_OF_THE_ABOVE}` only when no "
                    "supplied label is an acceptable canonical topic for this "
                    "passage, whether because the proposed topic does not "
                    "belong or because every available form is materially "
                    "unsuitable."
                ),
                (
                    f"6. Do not select `{NONE_OF_THE_ABOVE}` merely because "
                    "you would prefer a minor stylistic variation. New "
                    "formulations are prohibited in this experiment."
                ),
                (
                    "7. Copy the selected response exactly, character for "
                    "character, apart from surrounding Markdown backticks."
                ),
                (
                    "8. Do not invent, rewrite, combine, expand, shorten, "
                    "pluralize, or otherwise alter any label."
                ),
                (
                    "9. Do not select a label from another group and do not "
                    "merge or split groups."
                ),
                (
                    "10. Use the source passage to decide which available "
                    "wording most faithfully and concisely names what the "
                    "passage expresses."
                ),
                (
                    "11. Group membership is an experimental constraint, not "
                    "proof that every listed label is a true synonym."
                ),
            ]
        else:
            abstention_rules += [
                (
                    f"2. Select `{NONE_OF_THE_ABOVE}` only when no supplied "
                    "label is an acceptable canonical topic for this passage, "
                    "whether because the proposed topic does not belong or "
                    "because every available form is materially unsuitable."
                ),
                (
                    f"3. Do not select `{NONE_OF_THE_ABOVE}` merely because "
                    "you would prefer a minor stylistic variation. New "
                    "formulations are prohibited in this experiment."
                ),
                (
                    "4. Copy the selected response exactly, character for "
                    "character, apart from surrounding Markdown backticks."
                ),
                (
                    "5. Do not invent, rewrite, combine, expand, shorten, "
                    "pluralize, or otherwise alter any label."
                ),
                (
                    "6. Do not select a label from another group and do not "
                    "merge or split groups."
                ),
                (
                    "7. Use the source passage to decide which available "
                    "wording most faithfully and concisely names what the "
                    "passage expresses."
                ),
                (
                    "8. Group membership is an experimental constraint, not "
                    "proof that every listed label is a true synonym."
                ),
            ]
        lines += abstention_rules
    else:
        lines += [
            (
                "1. Select exactly one listed label from every candidate "
                "group. Do not omit or reject a group."
            ),
            (
                "2. Copy the selected label exactly, character for character, "
                "apart from surrounding Markdown backticks."
            ),
            (
                "3. Do not invent, rewrite, combine, expand, shorten, "
                "pluralize, or otherwise alter any label."
            ),
            (
                "4. Do not select a label from another group and do not merge "
                "or split groups."
            ),
            (
                "5. Use the source passage to decide which available wording "
                "most faithfully and concisely names what the passage "
                "expresses."
            ),
            (
                "6. Group membership is an experimental constraint, not proof "
                "that every listed label is a true synonym."
            ),
        ]
    lines += [
        "",
        "## Required response structure",
        "",
        "## Canonical form selections",
        "",
        (
            "Give one line per group, in group order, formatted as "
            "`<group letter>. <exact selected label>`."
        ),
        (
            "Use no bullets, explanations, confidence labels, or alternative "
            "forms in this section. A fictional syntax example is "
            "`Z. Example Topic`."
        ),
        "",
        "## Selection note",
        "",
        (
            "In no more than three sentences, identify every abstention. For "
            "an abstention based on cross-group redundancy, name the retained "
            "group judged to express nearly the same underlying topic. Do not "
            "propose new topic wording."
            if (
                prefer_none_for_cross_group_overlap
                and use_tight_overlap_standard
            )
            else
            "In no more than three sentences, identify every abstention. For "
            "an abstention based on cross-group redundancy, name the retained "
            "group judged substantially equivalent. Do not propose new topic "
            "wording."
            if prefer_none_for_cross_group_overlap
            else
            "In no more than two sentences, identify every abstention and any "
            "other group in which the choice was especially uncertain. Do "
            "not propose new topic wording."
            if allow_none_of_the_above
            else
            "In no more than two sentences, identify every singleton "
            "abstention and any other group in which the choice was especially "
            "uncertain. Do not propose new topic wording."
            if allow_none_for_singletons
            else
            "In no more than two sentences, identify any group in which the "
            "forced choice was especially uncertain. Do not propose new topic "
            "wording."
        ),
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-envelope", required=True, type=Path)
    parser.add_argument("--clusters", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument(
        "--mode",
        choices=("canonical-set", "canonical-form-selection"),
        default="canonical-set",
        help="Prompt task to build (default: canonical-set)",
    )
    parser.add_argument(
        "--allow-none-of-the-above",
        action="store_true",
        help=(
            "Add an explicit None of the Above response to every group in "
            "canonical-form-selection mode"
        ),
    )
    parser.add_argument(
        "--allow-none-for-singletons",
        action="store_true",
        help=(
            "Include singleton groups and add None of the Above only to them "
            "in canonical-form-selection mode"
        ),
    )
    parser.add_argument(
        "--normalize-option-style",
        action="store_true",
        help=(
            "Mechanically title-capitalize candidate labels and put spaces "
            "around slashes in canonical-form-selection mode"
        ),
    )
    parser.add_argument(
        "--prefer-none-for-cross-group-overlap",
        action="store_true",
        help=(
            "Tell models to retain one representative group and abstain from "
            "substantially equivalent groups; requires "
            "--allow-none-of-the-above"
        ),
    )
    parser.add_argument(
        "--cross-group-overlap-standard",
        choices=("substantially-similar", "nearly-the-same"),
        default="substantially-similar",
        help=(
            "Semantic-equivalence wording used by cross-group deduplication "
            "(default: substantially-similar)"
        ),
    )
    args = parser.parse_args()

    if args.mode != "canonical-form-selection" and (
        args.allow_none_of_the_above
        or args.allow_none_for_singletons
        or args.normalize_option_style
        or args.prefer_none_for_cross_group_overlap
    ):
        parser.error(
            "form-selection options require --mode "
            "canonical-form-selection"
        )
    if (
        args.allow_none_of_the_above
        and args.allow_none_for_singletons
    ):
        parser.error(
            "--allow-none-of-the-above and --allow-none-for-singletons are "
            "mutually exclusive"
        )
    if (
        args.prefer_none_for_cross_group_overlap
        and not args.allow_none_of_the_above
    ):
        parser.error(
            "--prefer-none-for-cross-group-overlap requires "
            "--allow-none-of-the-above"
        )
    if (
        args.cross_group_overlap_standard != "substantially-similar"
        and not args.prefer_none_for_cross_group_overlap
    ):
        parser.error(
            "--cross-group-overlap-standard requires "
            "--prefer-none-for-cross-group-overlap"
        )

    source_text = args.source_envelope.read_text(encoding="utf-8")
    cluster_data = read_object(args.clusters)
    rendered = (
        render(source_text, cluster_data)
        if args.mode == "canonical-set"
        else render_form_selection(
            source_text,
            cluster_data,
            allow_none_of_the_above=args.allow_none_of_the_above,
            allow_none_for_singletons=args.allow_none_for_singletons,
            normalize_options=args.normalize_option_style,
            prefer_none_for_cross_group_overlap=(
                args.prefer_none_for_cross_group_overlap
            ),
            cross_group_overlap_standard=(
                args.cross_group_overlap_standard
            ),
        )
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        rendered,
        encoding="utf-8",
    )
    print(f"wrote cluster topic-synthesis prompt to {args.output}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        raise SystemExit(f"error: {exc}")
