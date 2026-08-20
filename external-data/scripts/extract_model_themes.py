#!/usr/bin/env python3
"""Assemble structured themes and title frequencies from schema-v3 records."""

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
        raise ValueError(f"{path} must contain a JSON object")
    return value


def normalized_reference(value: str) -> str:
    return re.sub(r"\s+", " ", value.replace("–", "-").replace("—", "-")).strip()


def mechanical_key(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip()).casefold()


def metadata_path_for(record_path: Path) -> Path:
    return record_path.with_name(
        record_path.name.replace("--record.json", "--metadata.json")
    )


def validate_themes(record: dict[str, Any], path: Path) -> list[dict[str, Any]]:
    values = record.get("themes")
    if not isinstance(values, list):
        raise ValueError(f"{path}: themes must be an array")
    themes = []
    for index, value in enumerate(values):
        prefix = f"{path}: themes[{index}]"
        if not isinstance(value, dict):
            raise ValueError(f"{prefix} must be an object")
        title = value.get("theme")
        description = value.get("description")
        supporting_topics = value.get("supporting_topics")
        supporting_teachings = value.get("supporting_teachings")
        evidence = value.get("evidence")
        confidence = value.get("confidence")
        if not isinstance(title, str) or not title.strip():
            raise ValueError(f"{prefix}.theme must be a non-empty string")
        if not isinstance(description, str) or not description.strip():
            raise ValueError(f"{prefix}.description must be a non-empty string")
        for field, items in (
            ("supporting_topics", supporting_topics),
            ("supporting_teachings", supporting_teachings),
            ("evidence", evidence),
        ):
            if not isinstance(items, list) or not all(
                isinstance(item, str) and item.strip() for item in items
            ):
                raise ValueError(f"{prefix}.{field} must be a string array")
        if not isinstance(confidence, str) or not confidence.strip():
            raise ValueError(f"{prefix}.confidence must be a non-empty string")
        themes.append({
            "theme": title.strip(),
            "description": description.strip(),
            "supporting_topics": supporting_topics,
            "supporting_teachings": supporting_teachings,
            "evidence": evidence,
            "confidence": confidence,
        })
    return themes


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--reference", help="Only include this Bible reference")
    parser.add_argument("--filename-glob", default="*--record.json")
    parser.add_argument(
        "--include-needs-review",
        action="store_true",
        help="Include parseable needs-review records when no error names themes",
    )
    args = parser.parse_args()

    record_paths = sorted(args.input_dir.glob(args.filename_glob))
    metadata_glob = args.filename_glob.replace("--record.json", "--metadata.json")
    metadata_paths = sorted(args.input_dir.glob(metadata_glob))
    if not record_paths and not metadata_paths:
        die(f"no files matching {args.filename_glob!r} in {args.input_dir}")

    responses: list[dict[str, Any]] = []
    exclusions: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []
    exact_frequency: Counter[str] = Counter()
    normalized_variants: dict[str, Counter[str]] = {}
    normalized_response_ids: dict[str, set[str]] = {}

    for metadata_path in metadata_paths:
        try:
            metadata = read_object(metadata_path)
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            failures.append({"file": metadata_path.name, "error": str(exc)})
            continue
        status = metadata.get("status", "unknown")
        if status == "request_error":
            failures.append({
                "file": metadata_path.name,
                "model": metadata.get("model"),
                "status": status,
                "error": metadata.get("error", "request error"),
            })

    for record_path in record_paths:
        metadata_path = metadata_path_for(record_path)
        try:
            record = read_object(record_path)
            metadata = read_object(metadata_path) if metadata_path.exists() else {}
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            failures.append({"file": record_path.name, "error": str(exc)})
            continue

        reference = record.get("reference")
        if not isinstance(reference, str):
            failures.append({"file": record_path.name, "error": "missing string reference"})
            continue
        if args.reference and normalized_reference(reference) != normalized_reference(args.reference):
            continue

        status = metadata.get("status", "unknown")
        validation_errors = metadata.get("validation_errors", [])
        if not isinstance(validation_errors, list):
            validation_errors = []
        theme_errors = [
            error
            for error in validation_errors
            if isinstance(error, str) and re.search(r"(?:^|\b)themes(?:\[|\.|\b)", error)
        ]
        if status == "needs_review" and not args.include_needs_review:
            exclusions.append({
                "file": record_path.name,
                "model": metadata.get("model"),
                "status": status,
                "reason": "needs_review record excluded by default",
            })
            continue
        if status == "needs_review" and theme_errors:
            exclusions.append({
                "file": record_path.name,
                "model": metadata.get("model"),
                "status": status,
                "reason": "validation error names themes",
                "theme_validation_errors": theme_errors,
            })
            continue
        if status not in {"valid", "needs_review", "unknown"}:
            exclusions.append({
                "file": record_path.name,
                "model": metadata.get("model"),
                "status": status,
                "reason": "record status is not usable",
            })
            continue

        try:
            themes = validate_themes(record, record_path)
        except ValueError as exc:
            failures.append({"file": record_path.name, "error": str(exc)})
            continue
        if not themes:
            exclusions.append({
                "file": record_path.name,
                "model": metadata.get("model"),
                "status": status,
                "reason": "record returned an empty themes array",
            })
            continue

        response_id = f"response_{len(responses) + 1:03d}"
        titles = [theme["theme"] for theme in themes]
        exact_frequency.update(titles)
        for title in titles:
            key = mechanical_key(title)
            normalized_variants.setdefault(key, Counter())[title] += 1
            normalized_response_ids.setdefault(key, set()).add(response_id)
        model = metadata.get("model")
        if not isinstance(model, str) or not model:
            model = record_path.name.removesuffix("--record.json").rsplit("--", 1)[-1]
        responses.append({
            "response_id": response_id,
            "model": model,
            "status": status,
            "validation_errors": validation_errors,
            "file": record_path.name,
            "topics": titles,
            "themes": themes,
        })

    if not responses:
        die("no usable nonempty theme responses found")

    exact_rows = [
        {"theme": title, "model_count": count}
        for title, count in sorted(
            exact_frequency.items(), key=lambda item: (-item[1], item[0].casefold())
        )
    ]
    normalized_rows = []
    for key, variants in normalized_variants.items():
        canonical = sorted(
            variants, key=lambda value: (-variants[value], value.casefold())
        )[0]
        normalized_rows.append({
            "theme": canonical,
            "normalized": key,
            "model_count": len(normalized_response_ids[key]),
            "variants": [
                {"theme": variant, "occurrences": count}
                for variant, count in sorted(
                    variants.items(), key=lambda item: item[0].casefold()
                )
            ],
        })
    normalized_rows.sort(
        key=lambda row: (-row["model_count"], row["theme"].casefold())
    )

    output = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "input_dir": str(args.input_dir),
        "reference": args.reference,
        "record_files_found": len(record_paths),
        "metadata_files_found": len(metadata_paths),
        "responses_included": len(responses),
        "needs_review_policy": (
            "Included only when parseable and no listed validation error names themes."
            if args.include_needs_review
            else "Excluded."
        ),
        "excluded_records": exclusions,
        "request_or_parse_failures": failures,
        "theme_mentions": sum(exact_frequency.values()),
        "distinct_exact_themes": len(exact_frequency),
        "exact_theme_frequencies": exact_rows,
        "distinct_mechanically_normalized_themes": len(normalized_rows),
        "mechanically_normalized_theme_frequencies": normalized_rows,
        "clustering_adapter_note": (
            "responses[].topics contains the exact theme-title strings solely "
            "for compatibility with cluster_model_topics_local.py; full "
            "structured records remain in responses[].themes."
        ),
        "responses": responses,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"wrote {len(responses)} responses, {sum(exact_frequency.values())} "
        f"theme mentions, and {len(normalized_rows)} mechanically normalized "
        f"titles to {args.output}"
    )
    if failures:
        print(f"recorded {len(failures)} request or parse failure(s)", file=sys.stderr)
    if exclusions:
        print(f"excluded {len(exclusions)} record(s)", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        die(str(exc))
