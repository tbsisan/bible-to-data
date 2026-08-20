#!/usr/bin/env python3
"""Assemble model topic arrays and exact-label frequencies from response files."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any


def die(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(2)


def read_object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("JSON response is not an object")
    return value


def response_object(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    match = re.fullmatch(
        r"\s*```(?:json)?[ \t]*\n?(.*?)\n?```\s*",
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if match:
        text = match.group(1)
    value = json.loads(text)
    if not isinstance(value, dict):
        raise ValueError("response JSON is not an object")
    return value


def normalized_reference(value: str) -> str:
    return re.sub(r"\s+", " ", value.replace("–", "-").replace("—", "-")).strip()


def mechanical_topic_key(value: str) -> str:
    """Normalize only presentation differences, never semantic wording."""
    return re.sub(r"\s+", " ", value.strip()).casefold()


def metadata_for(response_path: Path) -> dict[str, Any]:
    path = response_path.with_name(
        response_path.name.replace("--response.txt", "--metadata.json")
    )
    try:
        return read_object(path)
    except (FileNotFoundError, json.JSONDecodeError, ValueError):
        return {}


def fallback_model(response_path: Path) -> str:
    return response_path.name.removesuffix("--response.txt").rsplit("--", 1)[-1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--reference", help="Only include this Bible reference")
    parser.add_argument("--filename-glob", default="*--response.txt")
    args = parser.parse_args()

    paths = sorted(args.input_dir.glob(args.filename_glob))
    if not paths:
        die(f"no files matching {args.filename_glob!r} in {args.input_dir}")

    responses: list[dict[str, Any]] = []
    parse_errors: list[dict[str, str]] = []
    frequency: Counter[str] = Counter()
    mechanical_frequency: dict[str, Counter[str]] = {}
    mechanical_response_ids: dict[str, set[str]] = {}
    for path in paths:
        try:
            record = response_object(path)
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            parse_errors.append({"file": path.name, "error": str(exc)})
            continue

        reference = record.get("reference")
        if not isinstance(reference, str):
            parse_errors.append({"file": path.name, "error": "missing string reference"})
            continue
        if args.reference and normalized_reference(reference) != normalized_reference(args.reference):
            continue
        topics = record.get("topics")
        if not isinstance(topics, list) or not all(
            isinstance(topic, str) and topic.strip() for topic in topics
        ):
            parse_errors.append({"file": path.name, "error": "topics is not a nonempty-string array"})
            continue

        metadata = metadata_for(path)
        model = metadata.get("model")
        if not isinstance(model, str) or not model:
            model = fallback_model(path)
        cleaned = [topic.strip() for topic in topics]
        frequency.update(cleaned)
        response_id = f"response_{len(responses) + 1:03d}"
        for topic in cleaned:
            key = mechanical_topic_key(topic)
            mechanical_frequency.setdefault(key, Counter())[topic] += 1
            mechanical_response_ids.setdefault(key, set()).add(response_id)
        responses.append({
            "response_id": response_id,
            "model": model,
            "status": metadata.get("status", "unknown"),
            "validation_errors": (
                metadata.get("validation_errors", [])
                if isinstance(metadata.get("validation_errors", []), list)
                else []
            ),
            "file": path.name,
            "topics": cleaned,
        })

    if not responses:
        die("no matching parseable responses found")

    frequency_rows = [
        {"topic": topic, "model_count": count}
        for topic, count in sorted(
            frequency.items(), key=lambda item: (-item[1], item[0].casefold())
        )
    ]
    mechanical_frequency_rows = []
    for key, variants in mechanical_frequency.items():
        canonical = sorted(variants, key=lambda value: (-variants[value], value.casefold()))[0]
        mechanical_frequency_rows.append({
            "topic": canonical,
            "normalized": key,
            "model_count": len(mechanical_response_ids[key]),
            "variants": [
                {"topic": variant, "occurrences": count}
                for variant, count in sorted(variants.items(), key=lambda item: item[0].casefold())
            ],
        })
    mechanical_frequency_rows.sort(key=lambda row: (-row["model_count"], row["topic"].casefold()))
    output = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "input_dir": str(args.input_dir),
        "reference": args.reference,
        "response_files_found": len(paths),
        "responses_included": len(responses),
        "parse_errors": parse_errors,
        "topic_mentions": sum(frequency.values()),
        "distinct_exact_topics": len(frequency),
        "exact_topic_frequencies": frequency_rows,
        "distinct_mechanically_normalized_topics": len(mechanical_frequency_rows),
        "mechanically_normalized_topic_frequencies": mechanical_frequency_rows,
        "responses": responses,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"wrote {len(responses)} responses, {sum(frequency.values())} topic mentions, "
        f"and {len(frequency)} exact labels to {args.output}"
    )
    if parse_errors:
        print(f"warning: skipped {len(parse_errors)} unparseable response(s)", file=sys.stderr)


if __name__ == "__main__":
    main()
