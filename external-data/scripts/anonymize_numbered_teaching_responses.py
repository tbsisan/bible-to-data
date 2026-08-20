#!/usr/bin/env python3
"""Extract anonymous numbered teaching lists from a generic OpenRouter run."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RESPONSES_DIR = ROOT / "external-data" / "derived-untracked" / "openrouter-runs"


def parse_teachings(path: Path) -> list[str]:
    lines = re.findall(r"(?m)^\s*\d+[.)]\s*(.+?)\s*$", path.read_text(encoding="utf-8"))
    return [re.sub(r"\s+", " ", line).strip(" -*_` ") for line in lines if line.strip()]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--responses-dir", type=Path, default=DEFAULT_RESPONSES_DIR)
    parser.add_argument("--prefix", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    paths = sorted(args.responses_dir.glob(f"{args.prefix}--*--response.txt"))
    if not paths:
        parser.error(f"no response files found for prefix {args.prefix!r}")
    records = [
        {"response_id": f"response_{index:03d}", "teachings": [parse_teachings(path)]}
        for index, path in enumerate(paths, start=1)
    ]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "anonymization": "Model names and filenames omitted; response IDs follow sorted response filenames.",
        "records": records,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(records)} anonymized responses to {args.output}")


if __name__ == "__main__":
    main()
