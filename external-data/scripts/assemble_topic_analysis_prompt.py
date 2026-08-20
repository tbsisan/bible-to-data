#!/usr/bin/env python3
"""Assemble a self-contained prompt for independent topic-family review."""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from extract_reference_topics import query, read_index


def mechanical_key(value: str) -> str:
    text = unicodedata.normalize("NFKC", value).casefold().strip()
    text = re.sub(r"\s+", " ", text)
    return re.sub(r"(?<=\w)[‐‑‒–—-](?=\w)", "", text)


def topic_rows(source: dict[str, Any]) -> list[dict[str, Any]]:
    variants: dict[str, Counter[str]] = defaultdict(Counter)
    response_ids: dict[str, set[str]] = defaultdict(set)
    for response in source["responses"]:
        for topic in response["topics"]:
            key = mechanical_key(topic)
            variants[key][topic] += 1
            response_ids[key].add(response["response_id"])
    rows = []
    for key, counts in variants.items():
        display = sorted(
            counts,
            key=lambda value: (-counts[value], value.casefold(), value),
        )[0]
        rows.append(
            {
                "display": display,
                "model_count": len(response_ids[key]),
                "variants": sorted(
                    counts.items(),
                    key=lambda item: (-item[1], item[0].casefold(), item[0]),
                ),
            }
        )
    return sorted(
        rows,
        key=lambda row: (-row["model_count"], row["display"].casefold()),
    )


def citation_text(row: dict[str, Any]) -> str:
    value = row["osis"].removeprefix("Bible:")
    return f"{value} (broad)" if row["scope"] == "broad" else value


def reference_section(result: dict[str, Any]) -> str:
    lines = [
        "### Nave's Topical Bible",
        "",
        "| Topic | Matching citation(s) |",
        "|---|---|",
    ]
    for row in result["sources"]["nave"]["topics"]:
        citations = "; ".join(citation_text(item) for item in row["citations"])
        lines.append(f"| {row['topic']} | {citations} |")

    lines += [
        "",
        "### Torrey's New Topical Textbook",
        "",
        "| Topic | Matching citation(s) |",
        "|---|---|",
    ]
    for row in result["sources"]["torrey"]["topics"]:
        citations = "; ".join(citation_text(item) for item in row["citations"])
        lines.append(f"| {row['topic']} | {citations} |")

    lines += [
        "",
        "### OpenBible.info",
        "",
        "| Topic | Vote-derived score | Matching citation(s) |",
        "|---|---:|---|",
    ]
    for row in result["sources"]["openbible"]["topics"]:
        citations = "; ".join(citation_text(item) for item in row["citations"])
        lines.append(f"| {row['topic']} | {row['score']} | {citations} |")
    return "\n".join(lines)


def cluster_section(paths: list[tuple[float, Path]]) -> str:
    lines = []
    for threshold, path in sorted(paths):
        source = json.loads(path.read_text(encoding="utf-8"))
        proposals = [
            cluster
            for cluster in source["clusters"]
            if cluster["member_count"] > 1
        ]
        lines += [
            f"### Distance threshold {threshold:.2f}",
            "",
            "| Cluster | Response support | Pairwise cosine similarity | Proposed members |",
            "|---|---:|---|---|",
        ]
        for cluster in proposals:
            similarity = cluster["pairwise_cosine_similarity"]
            similarity_text = (
                f"min {similarity['minimum']:.4f}; "
                f"avg {similarity['average']:.4f}; "
                f"max {similarity['maximum']:.4f}"
            )
            members = "; ".join(
                f"`{member['text']}`" for member in cluster["members"]
            )
            lines.append(
                f"| {cluster['cluster_id']} | {cluster['response_support']} | "
                f"{similarity_text} | {members} |"
            )
        if not proposals:
            lines.append("| — | — | — | _No non-singleton proposals._ |")
        lines.append("")
    return "\n".join(lines).rstrip()


def parse_cluster(value: str) -> tuple[float, Path]:
    try:
        threshold, path = value.split("=", 1)
        return float(threshold), Path(path)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "--cluster must be THRESHOLD=PATH"
        ) from exc


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--topics", type=Path, required=True)
    parser.add_argument("--reference", required=True)
    parser.add_argument("--translation")
    parser.add_argument("--run-label")
    parser.add_argument(
        "--index",
        type=Path,
        default=Path(
            "external-data/derived-untracked/topical-indexes/"
            "reference-topic-citations.jsonl"
        ),
    )
    parser.add_argument(
        "--cluster",
        action="append",
        type=parse_cluster,
        required=True,
    )
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    source_text = args.source.read_text(encoding="utf-8").strip()
    topics = json.loads(args.topics.read_text(encoding="utf-8"))
    references = query(read_index(args.index), args.reference)
    mechanical_rows = topic_rows(topics)

    frequency_lines = [
        "| Mechanically normalized display label | Model support | Preserved exact raw variants |",
        "|---|---:|---|",
    ]
    for row in mechanical_rows:
        variant_text = "; ".join(
            f"`{variant}` ({count})" for variant, count in row["variants"]
        )
        frequency_lines.append(
            f"| {row['display']} | {row['model_count']} | {variant_text} |"
        )

    model_lines = [
        "| Model | Validation status | Submitted topics |",
        "|---|---|---|",
    ]
    for response in topics["responses"]:
        submitted = "; ".join(f"`{topic}`" for topic in response["topics"])
        model_lines.append(
            f"| `{response['model']}` | {response['status']} | {submitted} |"
        )

    exact_count = topics["distinct_exact_topics"]
    mechanical_count = len(mechanical_rows)
    valid_count = sum(
        response["status"] == "valid" for response in topics["responses"]
    )
    review_count = sum(
        response["status"] == "needs_review"
        for response in topics["responses"]
    )
    review_responses = [
        response
        for response in topics["responses"]
        if response["status"] == "needs_review"
    ]
    topic_error_models = [
        response["model"]
        for response in review_responses
        if any(
            re.search(r"\btopics?\b", str(error), flags=re.IGNORECASE)
            for error in response.get("validation_errors", [])
        )
    ]
    review_lines = [
        "| Model | Listed validation errors |",
        "|---|---|",
    ]
    for response in review_responses:
        errors = response.get("validation_errors", [])
        error_text = (
            "; ".join(f"`{str(error)}`" for error in errors)
            if errors
            else "— no validation-error details recorded"
        )
        review_lines.append(f"| `{response['model']}` | {error_text} |")

    translation = args.translation
    if not translation:
        match = re.search(
            r"^translation:\s*(.+?)\s*$",
            source_text,
            flags=re.MULTILINE | re.IGNORECASE,
        )
        translation = match.group(1) if match else "unspecified"
    run_label = args.run_label or "unspecified"
    reference_counts = {
        source: references["sources"][source]["topic_count"]
        for source in ("nave", "torrey", "openbible")
    }

    prompt = f"""# Independent topic-family analysis task

## Role and objective

Act as an independent semantic reviewer for a repeated Bible-to-data extraction
run. Reconcile the submitted topic labels into human-reviewable semantic
families, propose a provisional canonical topic set for the passage, and rank
the models by candidate-family coverage.

Use only the evidence in this prompt. Do not search the web, query another
model, assume an existing taxonomy, or infer the conclusions of another
reviewer.

## Non-negotiable review principles

1. Treat the passage wording as primary evidence.
2. Use Nave, Torrey, and OpenBible as secondary topical evidence, not as a
   forced closed taxonomy.
3. Treat OpenBible numbers only as vote-derived association scores. They are
   not correctness or confidence scores.
4. Keep citations marked `broad` visibly qualified; a broad overlap is weaker
   evidence than a verse-specific match.
5. Treat frequency as agreement evidence, not truth.
6. Treat embedding clusters as reconciliation suggestions, never as automatic
   canonicalization.
7. **Do not merge concepts merely because they occur close together, share an
   object or recipient, or appear in the same source-text scenario.** A
   participant, a commanded action toward that participant, and a different
   action toward the same participant may require separate families.
8. Distinguish mechanical normalization from semantic merging. Case,
   whitespace, and harmless punctuation variants must be collapsed for display
   and scoring; semantic equivalence still requires review.
9. Keep a source/reference-supported candidate as an explicit zero-support
   family when no model named it. Do not hide such omissions by folding the
   concept into a nearby observed label.
10. Count each reviewed family at most once per model. Repeated or synonymous
    raw labels from one model cannot inflate its coverage.

## Evidence hierarchy

When evidence conflicts, use this order:

1. Exact source wording and distinctions.
2. Verse-specific or narrow reference-index matches.
3. Broad reference-index matches, visibly qualified.
4. Embedding-cluster proposals.
5. Raw model frequency.

## Input A — source envelope

<source_envelope>
{source_text}
</source_envelope>

## Input B — run summary and submitted topic frequencies

- Passage: **{references['reference']}**
- Translation: **{translation}**
- Run label: **{run_label}**
- Responses included: **{topics['responses_included']}**
- Statuses: **{valid_count} valid; {review_count} needs_review**
- Topic mentions: **{topics['topic_mentions']}**
- Distinct exact raw labels: **{exact_count}**
- Mechanically normalized display labels: **{mechanical_count}**

Every included `needs_review` response has a parseable topic array. Review its
listed validation errors before deciding inclusion: `needs_review` is not by
itself a topic failure.

{chr(10).join(review_lines) if review_responses else "_No included response has needs_review status._"}

{"No listed validation error names the topic field, so include every needs_review response in this run's topic-family analysis and coverage scoring." if review_responses and not topic_error_models else ("The following needs_review models have an error naming the topic field and require an explicit inclusion decision: " + ", ".join(f"`{model}`" for model in topic_error_models) + "." if topic_error_models else "")}

The counts below are model support. Exact raw spellings remain visible inside
their mechanically normalized row.

{chr(10).join(frequency_lines)}

## Input C — per-model topic submissions

Use this table to calculate family support and per-model coverage. Preserve
the model identifiers and validation statuses exactly.

{chr(10).join(model_lines)}

## Input D — complete local reference-index evidence

Reference-topic counts: **Nave: {reference_counts['nave']}; Torrey:
{reference_counts['torrey']}; OpenBible: {reference_counts['openbible']}**.
Every matching topic returned by the normalized local index is included below.

{reference_section(references)}

## Input E — local embedding-cluster proposals

Method: agglomerative complete-linkage clustering over cosine distance using
`BAAI/bge-small-en-v1.5`. Only non-singleton clusters are shown because
singletons make no grouping suggestion.

Joins present at or below 0.24 are primary reconciliation evidence: normally
adopt them or give a passage-based reason for declining them. Joins first
appearing at 0.26–0.30 are secondary leads and require source-text plus
reference-index support. Persistent clusters are intentionally repeated under
each threshold so you can see their stability.

{cluster_section(args.cluster)}

## Required analysis procedure

1. Confirm the mechanical-normalization rows. Do not present case-only,
   whitespace-only, or harmless-punctuation variants as separate topics.
2. Review the passage, reference evidence, and all cluster proposals.
3. Assign every mechanically normalized observed label to exactly one semantic
   family. If a label truly cannot be assigned, mark it `unmapped` and explain
   why.
4. Add explicit zero-support candidate families for important source/reference
   concepts that no model named.
5. For every non-singleton join proposed through 0.30, record whether it is
   adopted, partly adopted, or declined, and give a source-based reason.
6. Mark each family candidate or non-candidate. Base candidate status on the
   passage and reference evidence, not frequency alone.
7. Recalculate family support by model. Count a family no more than once per
   model.
8. Rank all models against the same provisional candidate set. Report
   candidate hits, candidate total, missing candidates, and non-candidate or
   unmapped output.
9. Interpret rankings as recall only. Discuss duplication, overproduction,
   validation status, and non-candidate output separately; high recall is not
   overall model quality.

## Required Markdown report

Return only the completed report, with these sections in this order:

### 1. Scope and method

State the passage, run label, response counts, treatment of any parseable
`needs_review` responses, mechanical-normalization rule, and evidence
hierarchy.

### 2. Reference-evidence synthesis

Summarize the most decision-relevant Nave, Torrey, and OpenBible evidence.
Distinguish direct/narrow matches from broad matches. Do not dump the full
input list again.

### 3. Reviewed family comparison

Use one compact table:

| Reviewed family | Candidate status | Model support | Assigned raw labels/variants | Passage/reference rationale |
|---|---|---:|---|---|

Requirements:

- Include every observed mechanically normalized label exactly once inside its
  assigned family.
- Include zero-support candidate families with model support `0` and raw labels
  shown as `—`.
- Never place raw labels in a free-floating singleton list that contradicts
  the reviewed family map.
- Keep distinct concepts separate even when they share an object, recipient,
  or nearby verse.
- Keep Markdown tables readable within roughly 180 columns; move long caveats
  into prose below the table.

### 4. Provisional candidate canonical set

Give a numbered list. Begin each item with only the canonical topic label in
bold, followed by an em dash; put all grounding or confidence information
outside the bold label. Example: `1. **Divine mercy** — directly
source-grounded and reference-supported.` Explicitly identify zero-support
candidates.

### 5. Coverage ranking

Rank every model in one table:

| Rank | Model | Status | Candidate hits/total | Missing candidate families | Non-candidate or unmapped output |
|---:|---|---|---:|---|---|

Resolve ties consistently. Score each family at most once per model.

### 6. Non-candidate output and quality caveats

Identify broad, inferred, participant-only, setting-only, duplicate, or
otherwise non-candidate output. Explain why recall is not precision or overall
schema quality.

### 7. Cluster reconciliation through 0.30

Use a compact table:

| First threshold | Proposed join | Decision | Reason |
|---:|---|---|---|

Mention every proposed non-singleton join through 0.30. You may list a stable
join once at its first threshold, but do not omit later additions to a
cluster.

### 8. Bottom line

Summarize consensus, meaningful disagreements, universal omissions, and the
most consequential accepted or rejected merges.

## Final audit before answering

- Did every observed mechanically normalized label appear in exactly one
  family?
- Are case and harmless-punctuation variants collapsed everywhere?
- Are all explicit zero-support source/reference candidates visible?
- Was every cluster join through 0.30 adopted, partly adopted, or declined?
- Were proximity, a shared object, or a shared recipient avoided as sufficient
  merger evidence?
- Was each family counted at most once per model?
- Were OpenBible scores described only as vote-derived associations?
- Were broad citations kept qualified?
- Were all {topics['responses_included']} models ranked?

Return only the Markdown report.
"""

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(prompt, encoding="utf-8")
    print(
        f"wrote self-contained prompt with {mechanical_count} normalized labels, "
        f"{topics['responses_included']} models, "
        f"{sum(reference_counts.values())} reference topics, and "
        f"{len(args.cluster)} cluster thresholds to {args.output}"
    )


if __name__ == "__main__":
    main()
