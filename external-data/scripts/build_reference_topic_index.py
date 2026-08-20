#!/usr/bin/env python3
"""Build one normalized, searchable JSONL index from Nave, Torrey, and OpenBible."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

from reference_topic_index import parse_osis


DEFAULT_ROOT = Path("external-data/raw-untracked/topical-indexes")
DEFAULT_OUTPUT = Path(
    "external-data/derived-untracked/topical-indexes/"
    "reference-topic-citations.jsonl"
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def make_record(
    source: str,
    topic: str,
    osis: str,
    source_file: Path,
    score: int | None = None,
) -> dict[str, Any]:
    return {
        "source": source,
        "topic": topic.strip(),
        **parse_osis(osis),
        "osis": osis,
        "score": score,
        "source_file": source_file.name,
    }


def xml_records(path: Path, source: str) -> Iterable[dict[str, Any]]:
    root = ET.parse(path).getroot()
    for glossary in root.iter("glossary"):
        active_term: str | None = None
        for child in glossary:
            if child.tag == "term":
                active_term = " ".join(child.itertext()).strip()
                continue
            if not active_term:
                continue
            for node in child.iter("scripRef"):
                osis = node.attrib.get("osisRef", "")
                if osis:
                    yield make_record(source, active_term, osis, path)


def openbible_records(path: Path) -> Iterable[dict[str, Any]]:
    with zipfile.ZipFile(path) as archive:
        lines = archive.read("topic-scores.txt").decode("utf-8").splitlines()[1:]
    for line in lines:
        fields = line.split("\t")
        if len(fields) != 3:
            continue
        topic, osis, score = fields
        yield make_record("openbible", topic, osis, path, int(score))


def record_key(record: dict[str, Any]) -> tuple[Any, ...]:
    return (
        record["source"],
        record["topic"],
        record["osis"],
        record["score"],
    )


def sort_key(record: dict[str, Any]) -> tuple[Any, ...]:
    return (
        record["source"],
        record["topic"].casefold(),
        record["book"],
        record["start_chapter"],
        record["start_verse"] or 0,
        record["end_chapter"],
        record["end_verse"] or 10**9,
        -(record["score"] or 0),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--nave",
        type=Path,
        default=DEFAULT_ROOT / "naves-topical-bible--ccel.xml",
    )
    parser.add_argument(
        "--torrey",
        type=Path,
        default=DEFAULT_ROOT / "torreys-new-topical-textbook--ccel.xml",
    )
    parser.add_argument(
        "--openbible",
        type=Path,
        default=DEFAULT_ROOT / "openbible-info-topic-scores--2026-07-22.zip",
    )
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    sources = {
        "nave": args.nave,
        "torrey": args.torrey,
        "openbible": args.openbible,
    }
    generated = [
        *xml_records(args.nave, "nave"),
        *xml_records(args.torrey, "torrey"),
        *openbible_records(args.openbible),
    ]
    records = sorted(
        {record_key(record): record for record in generated}.values(),
        key=sort_key,
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        "".join(
            json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n"
            for record in records
        ),
        encoding="utf-8",
    )

    counts = Counter(record["source"] for record in records)
    metadata = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "format": "one normalized topic-citation record per JSONL line",
        "output": str(args.output),
        "record_count": len(records),
        "records_by_source": dict(sorted(counts.items())),
        "source_files": {
            name: {
                "path": str(path),
                "sha256": sha256(path),
            }
            for name, path in sources.items()
        },
    }
    metadata_path = args.output.with_suffix(".metadata.json")
    metadata_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"wrote {len(records)} normalized citations "
        f"({', '.join(f'{name}={counts[name]}' for name in sorted(counts))}) "
        f"to {args.output}"
    )
    print(f"wrote provenance metadata to {metadata_path}")


if __name__ == "__main__":
    main()
