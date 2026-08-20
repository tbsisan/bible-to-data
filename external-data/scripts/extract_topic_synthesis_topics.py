#!/usr/bin/env python3
"""Extract canonical-topic lists from completed topic-synthesis responses."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any


SECTION_START = re.compile(
    r"(?im)^#{1,6}\s+Authoritative canonical topics\s*$"
)
SECTION_END = re.compile(r"(?im)^#{1,6}\s+Consolidation note\s*$")
NUMBERED_ITEM = re.compile(r"^\s*\d+[.)]\s+(.+?)\s*$")
STARTING_BOLD = re.compile(r"^\*\*(.+?)\*\*")


def read_object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def extract_reference(manifest: dict[str, Any]) -> str:
    prompt_file = manifest.get("prompt_file")
    if not isinstance(prompt_file, str) or not prompt_file:
        return "Unknown reference"
    try:
        prompt = Path(prompt_file).read_text(encoding="utf-8")
    except OSError:
        return "Unknown reference"
    patterns = (
        r"(?m)^#\s+Canonical topic synthesis for\s+(.+?)\s*$",
        r"(?m)^#\s+Candidate topics for\s+(.+?)\s*$",
    )
    for pattern in patterns:
        match = re.search(pattern, prompt)
        if match:
            return match.group(1)
    return "Unknown reference"


def normalize_label(value: str) -> str:
    value = unicodedata.normalize("NFKC", value)
    value = "".join(
        "-" if unicodedata.category(character) == "Pd" else character
        for character in value
    )
    return re.sub(r"\s+", " ", value).strip().casefold()


def clean_label(value: str) -> str:
    value = re.sub(r"[*_`]", "", value)
    return re.sub(r"\s+", " ", value).strip().rstrip(".:")


def primary_label(item: str) -> str:
    bold = STARTING_BOLD.match(item)
    if bold:
        return clean_label(bold.group(1))
    value = re.split(r"\s+[–—-]\s+|:\s+", item, maxsplit=1)[0]
    return clean_label(value)


def extract_topics(text: str) -> list[dict[str, str]]:
    start = SECTION_START.search(text)
    if not start:
        raise ValueError("missing Authoritative canonical topics section")
    end = SECTION_END.search(text, start.end())
    if not end:
        raise ValueError("missing Consolidation note section")
    topics = []
    seen: set[str] = set()
    for line in text[start.end() : end.start()].splitlines():
        item = NUMBERED_ITEM.match(line)
        if not item:
            continue
        raw_item = item.group(1).strip()
        raw_label = primary_label(raw_item)
        normalized = normalize_label(raw_label)
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        topics.append(
            {
                "raw_label": raw_label,
                "normalized_label": normalized,
                "raw_item": raw_item,
            }
        )
    if not topics:
        raise ValueError("canonical-topic section has no numbered topics")
    return topics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    manifest = read_object(args.manifest)
    manifest_results = manifest.get("results")
    if not isinstance(manifest_results, dict):
        raise ValueError("manifest has no results object")

    responses = []
    parse_errors = []
    frequencies: dict[str, Counter[str]] = {}
    response_ids: dict[str, set[str]] = {}
    for model in manifest.get("models", []):
        result = manifest_results.get(model)
        if not isinstance(result, dict):
            parse_errors.append({"model": model, "error": "missing result"})
            continue
        response_path = Path(str(result.get("response_file", "")))
        try:
            topics = extract_topics(response_path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            parse_errors.append({"model": model, "error": str(exc)})
            continue
        response_id = f"response_{len(responses) + 1:03d}"
        for topic in topics:
            normalized = topic["normalized_label"]
            frequencies.setdefault(normalized, Counter())[
                topic["raw_label"]
            ] += 1
            response_ids.setdefault(normalized, set()).add(response_id)
        responses.append(
            {
                "response_id": response_id,
                "model": model,
                "status": result.get("status", "unknown"),
                "file": str(response_path),
                "topics": [topic["raw_label"] for topic in topics],
                "topic_records": topics,
            }
        )

    frequency_rows = []
    for normalized, variants in frequencies.items():
        canonical = sorted(
            variants,
            key=lambda value: (-variants[value], value.casefold()),
        )[0]
        frequency_rows.append(
            {
                "topic": canonical,
                "normalized": normalized,
                "model_count": len(response_ids[normalized]),
                "variants": [
                    {"topic": variant, "occurrences": count}
                    for variant, count in sorted(
                        variants.items(),
                        key=lambda item: item[0].casefold(),
                    )
                ],
            }
        )
    frequency_rows.sort(
        key=lambda row: (-row["model_count"], row["topic"].casefold())
    )
    records = [
        {
            "model": response["model"],
            "response_status": response["status"],
            "response_file": response["file"],
            "candidate_section_present": True,
            "candidate_topics": [
                {
                    "raw_label": topic["raw_label"],
                    "normalized_label": topic["normalized_label"],
                    "source_format": "numbered-synthesis",
                }
                for topic in response["topic_records"]
            ],
        }
        for response in responses
    ]
    output = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "manifest": str(args.manifest),
        "reference": extract_reference(manifest),
        "responses_included": len(responses),
        "parse_errors": parse_errors,
        "topic_mentions": sum(
            len(response["topics"]) for response in responses
        ),
        "distinct_mechanically_normalized_topics": len(frequency_rows),
        "mechanically_normalized_topic_frequencies": frequency_rows,
        "responses": responses,
        "records": records,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"wrote {len(responses)} responses, "
        f"{output['topic_mentions']} topic mentions, and "
        f"{len(frequency_rows)} normalized labels to {args.output}"
    )
    if parse_errors:
        print(f"warning: {len(parse_errors)} parse error(s)")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        raise SystemExit(f"error: {exc}")
