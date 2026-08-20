#!/usr/bin/env python3
"""Load passage-review context for generated ranking apps."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CATALOG = ROOT / "external-data" / "ranking-app" / "passage-contexts.json"


def normalized_reference(value: str) -> str:
    return re.sub(r"\s+", " ", value.replace("–", "-").replace("—", "-")).strip().casefold()


def parse_source_envelope(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    try:
        header, remainder = text.split("## Source text", 1)
    except ValueError as exc:
        raise ValueError(f"{path}: missing ## Source text section") from exc
    source_text = re.split(r"(?m)^##\s+", remainder.lstrip("\n"), maxsplit=1)[0].strip()
    if not source_text or "[Paste the complete authorized text here.]" in source_text:
        raise ValueError(f"{path}: source text has not been supplied")
    metadata = {
        match.group(1): match.group(2).strip()
        for match in re.finditer(r"(?m)^([a-z][a-z0-9_]*):\s*(.*?)\s*$", header)
    }
    missing = [key for key in ("id", "reference", "pericope_title", "translation") if not metadata.get(key)]
    if missing:
        raise ValueError(f"{path}: missing passage metadata: {', '.join(missing)}")
    return {**metadata, "text": source_text}


def context_from_catalog_entry(
    entry_key: str, entry: dict[str, Any], catalog_path: Path, source_envelope: Path | None = None,
) -> dict[str, str]:
    envelope_path = source_envelope or ROOT / str(entry.get("source_envelope", ""))
    metadata = parse_source_envelope(envelope_path)
    summary = entry.get("summary")
    if not isinstance(summary, str) or not summary.strip():
        raise ValueError(f"{catalog_path}: {entry_key} has no summary")
    return {
        "id": metadata["id"],
        "reference": metadata["reference"],
        "title": metadata["pericope_title"],
        "summary": summary.strip(),
        "translation": metadata["translation"],
        "text": metadata["text"],
    }


def load_passage_context(
    reference: str,
    translation: str = "TIB",
    source_envelope: Path | None = None,
    catalog_path: Path = DEFAULT_CATALOG,
) -> dict[str, str]:
    catalog: dict[str, Any] = json.loads(catalog_path.read_text(encoding="utf-8"))
    if not isinstance(catalog, dict):
        raise ValueError(f"{catalog_path}: expected an object")

    entry_key = None
    entry = None
    for key, candidate in catalog.items():
        if not isinstance(candidate, dict):
            continue
        candidate_path = ROOT / str(candidate.get("source_envelope", ""))
        try:
            metadata = parse_source_envelope(candidate_path)
        except (OSError, ValueError):
            continue
        if normalized_reference(metadata["reference"]) == normalized_reference(reference) and metadata["translation"].casefold() == translation.casefold():
            entry_key, entry = key, candidate
            break
    if entry is None:
        raise ValueError(f"{catalog_path}: no passage context for {reference!r} ({translation})")

    context = context_from_catalog_entry(entry_key, entry, catalog_path, source_envelope)
    metadata = context
    if normalized_reference(metadata["reference"]) != normalized_reference(reference):
        raise ValueError(f"passage context reference does not match {reference!r}")
    if metadata["translation"].casefold() != translation.casefold():
        raise ValueError(f"passage context translation does not match {translation!r}")
    return context


def load_passage_context_for_prefix(
    source_prefix: str, catalog_path: Path = DEFAULT_CATALOG,
) -> dict[str, str]:
    catalog: dict[str, Any] = json.loads(catalog_path.read_text(encoding="utf-8"))
    matches = []
    for key, entry in catalog.items():
        if not isinstance(entry, dict):
            continue
        passage_id = key.rsplit("--", 1)[0]
        if passage_id in source_prefix:
            matches.append((len(passage_id), key, entry))
    if not matches:
        raise ValueError(f"{catalog_path}: no passage context matching source prefix {source_prefix!r}")
    _, key, entry = max(matches)
    return context_from_catalog_entry(key, entry, catalog_path)
