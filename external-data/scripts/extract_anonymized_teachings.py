#!/usr/bin/env python3
"""Extract teaching-label arrays from validated pilot records without model identity."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT_DIR = ROOT / "external-data" / "derived-untracked" / "luke-pilot"
DEFAULT_OUTPUT = DEFAULT_INPUT_DIR / "teachings-anonymized.json"


def die(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(2)


def read_record(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        die(f"invalid record JSON in {path}: {exc.msg}")
    if not isinstance(value, dict):
        die(f"record is not a JSON object: {path}")
    return value


def teaching_labels(record: dict[str, Any], path: Path) -> list[list[str]]:
    teachings = record.get("teachings")
    if not isinstance(teachings, list):
        die(f"record has no teachings array: {path}")
    labels: list[list[str]] = []
    for index, teaching in enumerate(teachings):
        values = teaching.get("teaching") if isinstance(teaching, dict) else None
        if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
            die(f"teachings[{index}].teaching is not a string array: {path}")
        labels.append(values)
    return labels


def normalized_reference(value: str) -> str:
    """Compare human-readable references without caring about dash typography."""
    return re.sub(r"\s+", " ", value.replace("–", "-").replace("—", "-")).strip()


def response_record(path: Path) -> dict[str, Any]:
    """Read a needs-review response only for its otherwise usable teaching labels."""
    response_path = path.with_name(path.name.replace("--metadata.json", "--response.txt"))
    text = response_path.read_text(encoding="utf-8")
    match = re.fullmatch(r"\s*```(?:json)?[ \t]*\n?(.*?)\n?```\s*", text, flags=re.IGNORECASE | re.DOTALL)
    return json.loads(match.group(1) if match else text)


def validated_record(path: Path) -> bool:
    """Keep needs-review record files out unless explicitly requested."""
    metadata_path = path.with_name(path.name.replace("--record.json", "--metadata.json"))
    if not metadata_path.exists():
        return True  # Preserve compatibility with legacy record-only outputs.
    try:
        metadata = read_record(metadata_path)
    except SystemExit:
        return False
    return metadata.get("status") == "valid"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT_DIR)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--reference", help="Only include records with this exact Bible reference")
    parser.add_argument("--filename-glob", default="*--record.json", help="Filename pattern used to select validated records")
    parser.add_argument("--exclude-filename-glob", action="append", default=[], help="Filename pattern to exclude; repeatable")
    parser.add_argument("--include-needs-review", action="store_true", help="Also include parseable needs-review responses for blinded teaching comparison")
    args = parser.parse_args()

    record_paths = sorted(
        path for path in args.input_dir.glob(args.filename_glob)
        if not any(path.match(pattern) for pattern in args.exclude_filename_glob)
        and validated_record(path)
    )
    if not record_paths:
        die(f"no validated records matching {args.filename_glob!r} found in {args.input_dir}")

    candidates: list[tuple[Path, dict[str, Any]]] = [(path, read_record(path)) for path in record_paths]
    if args.include_needs_review:
        metadata_glob = args.filename_glob.replace("--record.json", "--metadata.json")
        for metadata_path in args.input_dir.glob(metadata_glob):
            if any(metadata_path.match(pattern.replace("--record.json", "--metadata.json")) for pattern in args.exclude_filename_glob):
                continue
            metadata = read_record(metadata_path)
            if metadata.get("status") != "needs_review":
                continue
            try:
                record_path = metadata_path.with_name(metadata_path.name.replace("--metadata.json", "--record.json"))
                record = read_record(record_path) if record_path.exists() else response_record(metadata_path)
                candidates.append((metadata_path, record))
            except (OSError, json.JSONDecodeError) as exc:
                die(f"could not read needs-review response for {metadata_path}: {exc}")

    anonymized_records = []
    for path, record in sorted(candidates, key=lambda item: item[0].name.replace("--metadata.json", "").replace("--record.json", "")):
        reference = record.get("reference")
        version = record.get("version")
        if not isinstance(reference, str) or not isinstance(version, str):
            die(f"record is missing string reference or version: {path}")
        if args.reference and normalized_reference(reference) != normalized_reference(args.reference):
            continue
        anonymized_records.append({
            "response_id": f"response_{len(anonymized_records) + 1:03d}",
            "reference": reference,
            "version": version,
            "teachings": teaching_labels(record, path),
        })

    if not anonymized_records:
        suffix = f" for reference {args.reference!r}" if args.reference else ""
        die(f"no validated --record.json files found{suffix} in {args.input_dir}")

    output = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "anonymization": "Model names, provider names, run filenames, and request metadata are omitted. response_id order follows sorted response stems.",
        "records": anonymized_records,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {len(anonymized_records)} anonymized records to {args.output}")


if __name__ == "__main__":
    main()
