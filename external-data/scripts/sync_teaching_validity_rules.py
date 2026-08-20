#!/usr/bin/env python3
"""Synchronize generated copies of the canonical teaching-validity rules."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RULES_PATH = ROOT / "pilot-kit" / "teaching-validity-rules.md"
TARGETS = [ROOT / "compile-teachings-prompt.txt"]
START = "<!-- BEGIN GENERATED: pilot-kit/teaching-validity-rules.md -->"
END = "<!-- END GENERATED: pilot-kit/teaching-validity-rules.md -->"


def synchronized_text(text: str, rules: str, path: Path) -> str:
    start = text.find(START)
    end = text.find(END)
    if start < 0 or end < 0 or end < start:
        raise ValueError(f"{path}: missing or malformed generated-section markers")
    end += len(END)
    generated = f"{START}\n{rules.rstrip()}\n{END}"
    return text[:start] + generated + text[end:]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true",
        help="Exit nonzero if a generated copy differs from the canonical source",
    )
    args = parser.parse_args()

    rules = RULES_PATH.read_text(encoding="utf-8")
    stale: list[Path] = []
    for path in TARGETS:
        current = path.read_text(encoding="utf-8")
        expected = synchronized_text(current, rules, path)
        if current == expected:
            print(f"current: {path.relative_to(ROOT)}")
            continue
        stale.append(path)
        if not args.check:
            path.write_text(expected, encoding="utf-8")
            print(f"updated: {path.relative_to(ROOT)}")

    if args.check and stale:
        for path in stale:
            print(f"stale: {path.relative_to(ROOT)}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
