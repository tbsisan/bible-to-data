#!/usr/bin/env python3
"""Query the normalized Nave, Torrey, and OpenBible topic-citation index."""

from __future__ import annotations

import argparse
import datetime as dt
import difflib
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from reference_topic_index import overlap_scope, overlaps, parse_passage


DEFAULT_INDEX = Path(
    "external-data/derived-untracked/topical-indexes/"
    "reference-topic-citations.jsonl"
)
SOURCE_LABELS = {
    "nave": "Nave's Topical Bible",
    "torrey": "Torrey's New Topical Textbook",
    "openbible": "OpenBible.info",
}


def read_index(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        raise FileNotFoundError(
            f"{path} does not exist; run "
            "external-data/scripts/build_reference_topic_index.py first"
        )
    records = []
    for line_number, line in enumerate(
        path.read_text(encoding="utf-8").splitlines(),
        start=1,
    ):
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_number}: {exc}") from exc
        if not isinstance(record, dict):
            raise ValueError(f"{path}:{line_number}: record is not an object")
        records.append(record)
    return records


def query(
    records: list[dict[str, Any]],
    reference: str,
) -> dict[str, Any]:
    target = parse_passage(reference)
    available_books = sorted({record["book"] for record in records})
    if target.book not in available_books:
        suggestions = difflib.get_close_matches(
            target.book,
            available_books,
            n=3,
            cutoff=0.5,
        )
        hint = f"; closest indexed books: {', '.join(suggestions)}" if suggestions else ""
        raise ValueError(
            f"book {target.book!r} is not present in the normalized index{hint}"
        )
    grouped: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(
        lambda: defaultdict(list)
    )
    for record in records:
        if overlaps(record, target):
            grouped[record["source"]][record["topic"]].append(
                {
                    "osis": record["osis"],
                    "scope": overlap_scope(record, target),
                    "score": record.get("score"),
                }
            )

    sources = {}
    for source in SOURCE_LABELS:
        topics = []
        for topic, citations in grouped[source].items():
            unique = {
                (row["osis"], row["scope"], row["score"]): row
                for row in citations
            }
            rows = sorted(
                unique.values(),
                key=lambda row: (
                    row["scope"] == "broad",
                    row["osis"],
                    -(row["score"] or 0),
                ),
            )
            scores = [row["score"] for row in rows if row["score"] is not None]
            topics.append(
                {
                    "topic": topic,
                    "score": max(scores) if scores else None,
                    "citations": rows,
                }
            )
        topics.sort(
            key=lambda row: (
                -(row["score"] or 0) if source == "openbible" else 0,
                row["topic"].casefold(),
            )
        )
        sources[source] = {
            "label": SOURCE_LABELS[source],
            "topic_count": len(topics),
            "topics": topics,
        }
    return {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "reference": target.label,
        "sources": sources,
    }


def citation_text(row: dict[str, Any]) -> str:
    value = row["osis"].removeprefix("Bible:")
    if row["scope"] == "broad":
        return f"{value} (broad)"
    return value


def as_markdown(result: dict[str, Any], index: Path) -> str:
    lines = [
        f"# Reference topics for {result['reference']}",
        "",
        f"Generated {dt.date.today().isoformat()} from `{index}`.",
        "",
        "OpenBible bracketed values are vote-derived association scores, not "
        "correctness scores. Citations extending outside the target are marked "
        "`broad`.",
        "",
    ]
    for source, label in SOURCE_LABELS.items():
        section = result["sources"][source]
        lines += [f"## {label}", ""]
        if not section["topics"]:
            lines += ["- _No overlapping topic labels._", ""]
            continue
        for topic in section["topics"]:
            score = f" [{topic['score']}]" if topic["score"] is not None else ""
            citations = ", ".join(
                citation_text(row) for row in topic["citations"]
            )
            lines.append(f"- {topic['topic']}{score} — {citations}")
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", action="append", required=True)
    parser.add_argument("--index", type=Path, default=DEFAULT_INDEX)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
    )
    args = parser.parse_args()

    records = read_index(args.index)
    results = [query(records, reference) for reference in args.reference]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.format == "json":
        value: Any = results[0] if len(results) == 1 else results
        text = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    else:
        text = "\n".join(as_markdown(result, args.index) for result in results)
    args.output.write_text(text, encoding="utf-8")
    counts = [
        sum(source["topic_count"] for source in result["sources"].values())
        for result in results
    ]
    print(
        f"wrote {len(results)} passage result(s) with "
        f"{sum(counts)} total source-topic matches to {args.output}"
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2)
