#!/usr/bin/env python3
"""Archive a completed Luke-pilot batch under a run label.

Renames its prompt and every model artifact consistently, then adds provenance
fields to all metadata records. This prevents the next run from overwriting the
prior run's prompt or results.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


def die(message: str) -> None:
    raise SystemExit(f"error: {message}")


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--prefix", required=True, help="Passage and translation prefix, without a trailing --")
    parser.add_argument("--run-label", required=True, help="For example: run-1")
    parser.add_argument("--source-text-format", required=True)
    args = parser.parse_args()

    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.run_label):
        die("--run-label may contain only lowercase letters, digits, and hyphens")
    marker = f"{args.prefix}--"
    files = [path for path in sorted(args.output_dir.glob(f"{args.prefix}--*")) if path.name != f"{args.prefix}--prompt.md.backup"]
    if not files:
        die(f"no files begin with {marker!r} in {args.output_dir}")
    if any(f"--{args.run_label}--" in path.name for path in files):
        die(f"{args.run_label!r} is already present; refusing to relabel")

    renamed: dict[Path, Path] = {}
    for path in files:
        target = path.with_name(path.name.replace(marker, f"{marker}{args.run_label}--", 1))
        if target.exists():
            die(f"destination exists: {target}")
        renamed[path] = target

    for path in files:
        if path.name.endswith("--metadata.json"):
            metadata = json.loads(path.read_text(encoding="utf-8"))
            metadata["run_label"] = args.run_label
            metadata["source_text_format"] = args.source_text_format
            prompt_file = metadata.get("prompt_file")
            if isinstance(prompt_file, str):
                metadata["prompt_file"] = prompt_file.replace(marker, f"{marker}{args.run_label}--", 1)
            write_json(path, metadata)

    for source, target in renamed.items():
        source.rename(target)
    print(f"labeled {len(files)} files as {args.run_label}")


if __name__ == "__main__":
    main()
