#!/usr/bin/env python3
"""Extract provisional canonical-topic lists from topic-analysis reports."""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from pathlib import Path
from typing import Any


SECTION_START = re.compile(
    r"(?im)^#{1,6}\s+4\.\s+Provisional candidate canonical set\s*$"
)
SECTION_END = re.compile(r"(?im)^#{1,6}\s+5\.\s+Coverage ranking\s*$")
NUMBERED_ITEM = re.compile(r"^\s*\d+\.\s+(.*)$")
TABLE_ITEM = re.compile(r"^\|\s*\d+\s*\|\s*([^|]+?)\s*\|")
BOLD_LABEL = re.compile(r"\*\*(.+?)\*\*")
BULLET_BOLD_LABEL = re.compile(r"^\s*-\s+\*\*(.+?)\*\*")
CODE_LABEL = re.compile(r"`([^`]+)`")


def normalize_label(value: str) -> str:
    value = unicodedata.normalize("NFKC", value)
    value = "".join(
        "-" if unicodedata.category(character) == "Pd" else character
        for character in value
    )
    value = re.sub(r"\s+", " ", value).strip()
    return value.casefold()


def clean_label(value: str) -> str:
    value = value.strip()
    value = re.sub(r"^\*\*|\*\*$", "", value)
    value = re.sub(r"^\(\d+\)\s*", "", value)
    return re.sub(r"\s+", " ", value).strip(" .:")


def section_four(text: str) -> str | None:
    start = SECTION_START.search(text)
    if not start:
        return None
    end = SECTION_END.search(text, start.end())
    return text[start.end() : end.start() if end else len(text)].strip()


def primary_label(item: str) -> str:
    bold = BOLD_LABEL.search(item)
    if bold:
        return clean_label(bold.group(1))
    value = re.split(r"\s+[–—-]\s+|\s+\(", item, maxsplit=1)[0]
    return clean_label(value)


def extract_labels(section: str) -> list[dict[str, Any]]:
    extracted: list[tuple[str, str]] = []
    in_zero_support_block = False
    for line in section.splitlines():
        numbered = NUMBERED_ITEM.match(line)
        if numbered:
            extracted.append((primary_label(numbered.group(1)), "numbered"))
            continue
        table = TABLE_ITEM.match(line)
        if table and table.group(1).strip().casefold() != "canonical topic":
            extracted.append((clean_label(table.group(1)), "table"))
            continue
        if "zero-support candidate" in line.casefold():
            in_zero_support_block = True
            for label in CODE_LABEL.findall(line):
                extracted.append((clean_label(label), "zero-support-inline"))
            continue
        if in_zero_support_block:
            bullet = BULLET_BOLD_LABEL.match(line)
            if bullet:
                extracted.append(
                    (clean_label(bullet.group(1)), "zero-support-bullet")
                )
            elif line.strip() and not line.lstrip().startswith("-"):
                in_zero_support_block = False

    labels: list[dict[str, Any]] = []
    seen: set[str] = set()
    for raw_label, source_format in extracted:
        normalized = normalize_label(raw_label)
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        labels.append(
            {
                "raw_label": raw_label,
                "normalized_label": normalized,
                "source_format": source_format,
            }
        )
    return labels


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {}
    return value if isinstance(value, dict) else {}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", required=True, type=Path)
    parser.add_argument(
        "--filename-glob",
        default="*--response.md",
        help="Response filename glob within --input-dir",
    )
    parser.add_argument(
        "--model",
        action="append",
        dest="models",
        default=[],
        help=(
            "Include only this exact metadata model ID; repeat to select "
            "multiple models"
        ),
    )
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    requested_models = list(dict.fromkeys(args.models))
    requested_model_set = set(requested_models)
    found_models: set[str] = set()
    records: list[dict[str, Any]] = []
    for response_path in sorted(args.input_dir.glob(args.filename_glob)):
        stem = response_path.name.removesuffix("--response.md")
        metadata_path = args.input_dir / f"{stem}--metadata.json"
        metadata = read_json(metadata_path)
        model = metadata.get("model", stem)
        if requested_model_set and model not in requested_model_set:
            continue
        found_models.add(model)
        validation = metadata.get("validation")
        missing_sections = (
            validation.get("missing_sections", [])
            if isinstance(validation, dict)
            else []
        )
        section = section_four(response_path.read_text(encoding="utf-8"))
        records.append(
            {
                "model": model,
                "response_status": metadata.get("status", "unknown"),
                "validation_missing_sections": (
                    missing_sections
                    if isinstance(missing_sections, list)
                    else []
                ),
                "response_file": str(response_path),
                "metadata_file": (
                    str(metadata_path) if metadata_path.exists() else None
                ),
                "candidate_section_present": section is not None,
                "candidate_topics": extract_labels(section) if section else [],
            }
        )

    missing_models = requested_model_set - found_models
    if missing_models:
        parser.error(
            "requested models have no matching response: "
            + ", ".join(sorted(missing_models))
        )

    frequencies: dict[str, dict[str, Any]] = {}
    for record in records:
        for topic in record["candidate_topics"]:
            normalized = topic["normalized_label"]
            row = frequencies.setdefault(
                normalized,
                {
                    "normalized_label": normalized,
                    "model_count": 0,
                    "raw_variants": set(),
                    "models": [],
                },
            )
            row["model_count"] += 1
            row["raw_variants"].add(topic["raw_label"])
            row["models"].append(record["model"])

    frequency_rows = []
    for row in frequencies.values():
        frequency_rows.append(
            {
                **row,
                "raw_variants": sorted(row["raw_variants"]),
                "models": sorted(row["models"]),
            }
        )
    frequency_rows.sort(
        key=lambda row: (-row["model_count"], row["normalized_label"])
    )
    output = {
        "input_dir": str(args.input_dir),
        "filename_glob": args.filename_glob,
        "model_filter": requested_models,
        "response_count": len(records),
        "candidate_section_count": sum(
            record["candidate_section_present"] for record in records
        ),
        "records": records,
        "responses": [
            {
                "response_id": f"response_{index:03d}",
                "model": record["model"],
                "status": record["response_status"],
                "topics": [
                    topic["raw_label"]
                    for topic in record["candidate_topics"]
                ],
            }
            for index, record in enumerate(records, start=1)
            if record["candidate_section_present"]
        ],
        "mechanical_frequencies": frequency_rows,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"wrote {len(records)} reports and "
        f"{len(frequency_rows)} normalized labels to {args.output}"
    )


if __name__ == "__main__":
    main()
