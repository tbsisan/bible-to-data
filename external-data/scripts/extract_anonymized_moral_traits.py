#!/usr/bin/env python3
"""Extract virtue and vice records without exposing model identity."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT_DIR = ROOT / "external-data" / "derived-untracked" / "micro-calibration" / "run-3"
DEFAULT_OUTPUT = ROOT / "external-data" / "derived-untracked" / "micro-calibration" / "moral-traits-anonymized.json"


def die(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(2)


def read_object(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        die(f"invalid JSON in {path}: {exc.msg}")
    if not isinstance(value, dict):
        die(f"JSON is not an object: {path}")
    return value


def normalized_reference(value: str) -> str:
    return re.sub(r"\s+", " ", value.replace("–", "-").replace("—", "-")).strip()


def response_record(metadata_path: Path) -> dict[str, Any]:
    response_path = metadata_path.with_name(metadata_path.name.replace("--metadata.json", "--response.txt"))
    text = response_path.read_text(encoding="utf-8")
    match = re.fullmatch(r"\s*```(?:json)?[ \t]*\n?(.*?)\n?```\s*", text, flags=re.IGNORECASE | re.DOTALL)
    value = json.loads(match.group(1) if match else text)
    if not isinstance(value, dict):
        raise ValueError("response JSON is not an object")
    return value


def validated_record(path: Path) -> bool:
    """Keep needs-review record files out unless explicitly requested."""
    metadata_path = path.with_name(path.name.replace("--record.json", "--metadata.json"))
    if not metadata_path.exists():
        return True  # Preserve compatibility with legacy record-only outputs.
    try:
        metadata = read_object(metadata_path)
    except SystemExit:
        return False
    return metadata.get("status") == "valid"


def moral_traits(record: dict[str, Any], path: Path) -> list[dict[str, Any]]:
    traits: list[dict[str, Any]] = []
    for field, label_field, trait_type in (("virtues", "virtue", "virtue"), ("vices", "vice", "vice")):
        values = record.get(field)
        if not isinstance(values, list):
            die(f"{path}: {field} must be an array")
        for index, value in enumerate(values):
            if not isinstance(value, dict):
                die(f"{path}: {field}[{index}] must be an object")
            label = value.get(label_field)
            passage_field = f"passage_{label_field}"
            passage_value = value.get(passage_field)
            applies_to = value.get("applies_to")
            sense = value.get("sense")
            contrasts = value.get("contrasted_with")
            evidence = value.get("evidence")
            confidence = value.get("confidence")
            notes = value.get("notes")
            if not isinstance(label, str) or not label.strip():
                die(f"{path}: {field}[{index}].{label_field} must be a non-empty string")
            if not isinstance(evidence, list) or not all(isinstance(item, str) for item in evidence):
                die(f"{path}: {field}[{index}].evidence must be a string array")
            if not isinstance(confidence, str):
                die(f"{path}: {field}[{index}].confidence must be a string")
            if passage_value is not None and not isinstance(passage_value, str):
                die(f"{path}: {field}[{index}].{passage_field} must be a string when present")
            if applies_to is not None and not isinstance(applies_to, str):
                die(f"{path}: {field}[{index}].applies_to must be a string when present")
            if sense is not None and not isinstance(sense, str):
                die(f"{path}: {field}[{index}].sense must be a string when present")
            if contrasts is not None and not isinstance(contrasts, list):
                die(f"{path}: {field}[{index}].contrasted_with must be an array when present")
            if notes is not None and not isinstance(notes, str):
                die(f"{path}: {field}[{index}].notes must be a string when present")
            traits.append({
                "trait_type": trait_type,
                **({passage_field: passage_value} if passage_value is not None else {}),
                **({"applies_to": applies_to} if applies_to is not None else {}),
                **({"sense": sense} if sense is not None else {}),
                **({"notes": notes} if notes is not None else {}),
                "label": label.strip(),
                **({"contrasted_with": contrasts} if contrasts is not None else {}),
                "evidence": evidence,
                "confidence": confidence,
            })
    return traits


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT_DIR)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--reference", help="Only include records with this exact Bible reference")
    parser.add_argument("--filename-glob", default="*--record.json")
    parser.add_argument("--exclude-filename-glob", action="append", default=[])
    parser.add_argument("--include-needs-review", action="store_true")
    args = parser.parse_args()

    record_paths = sorted(
        path for path in args.input_dir.glob(args.filename_glob)
        if not any(path.match(pattern) for pattern in args.exclude_filename_glob)
        and validated_record(path)
    )
    if not record_paths:
        die(f"no records matching {args.filename_glob!r} found in {args.input_dir}")

    candidates: list[tuple[Path, dict[str, Any]]] = [(path, read_object(path)) for path in record_paths]
    if args.include_needs_review:
        metadata_glob = args.filename_glob.replace("--record.json", "--metadata.json")
        for metadata_path in args.input_dir.glob(metadata_glob):
            if any(metadata_path.match(pattern.replace("--record.json", "--metadata.json")) for pattern in args.exclude_filename_glob):
                continue
            metadata = read_object(metadata_path)
            if metadata.get("status") != "needs_review":
                continue
            try:
                record_path = metadata_path.with_name(metadata_path.name.replace("--metadata.json", "--record.json"))
                record = read_object(record_path) if record_path.exists() else response_record(metadata_path)
                candidates.append((metadata_path, record))
            except (OSError, ValueError, json.JSONDecodeError) as exc:
                die(f"could not read needs-review response for {metadata_path}: {exc}")

    anonymized_records = []
    for path, record in sorted(candidates, key=lambda item: item[0].name.replace("--metadata.json", "").replace("--record.json", "")):
        reference = record.get("reference")
        version = record.get("version")
        if not isinstance(reference, str) or not isinstance(version, str):
            die(f"{path}: record is missing string reference or version")
        if args.reference and normalized_reference(reference) != normalized_reference(args.reference):
            continue
        anonymized_records.append({
            "response_id": f"response_{len(anonymized_records) + 1:03d}",
            "reference": reference,
            "version": version,
            "traits": moral_traits(record, path),
        })

    if not anonymized_records:
        die("no matching usable records found")
    output = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "anonymization": "Model/provider identity and run filenames are omitted. Passage-specific trait wording, bearer, sense, notes, contrasts, evidence, and confidence are retained for review when present.",
        "records": anonymized_records,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    trait_count = sum(len(record["traits"]) for record in anonymized_records)
    print(f"wrote {len(anonymized_records)} anonymized responses with {trait_count} virtue/vice entries to {args.output}")


if __name__ == "__main__":
    main()
