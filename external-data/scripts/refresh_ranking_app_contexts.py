#!/usr/bin/env python3
"""Refresh generated ranking-app assets and attach passage-review context."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from ranking_passage_context import DEFAULT_CATALOG, load_passage_context_for_prefix


ROOT = Path(__file__).resolve().parents[2]
APP_SOURCE_DIR = ROOT / "external-data" / "ranking-app"
DEFAULT_SEARCH_ROOT = ROOT / "external-data" / "derived-untracked"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--search-root", type=Path, default=DEFAULT_SEARCH_ROOT)
    parser.add_argument("--passage-context-catalog", type=Path, default=DEFAULT_CATALOG)
    args = parser.parse_args()

    paths = sorted(
        path for path in args.search_root.rglob("data.json")
        if any(part.endswith("ranker") for part in path.parts)
    )
    if not paths:
        raise SystemExit(f"error: no ranking-app data files under {args.search_root}")
    for data_path in paths:
        data = json.loads(data_path.read_text(encoding="utf-8"))
        source_prefix = data.get("source_prefix")
        if not isinstance(source_prefix, str):
            raise ValueError(f"{data_path}: missing source_prefix")
        data["passage"] = load_passage_context_for_prefix(source_prefix, args.passage_context_catalog)
        data_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        for filename in ("index.html", "app.js", "styles.css"):
            shutil.copy2(APP_SOURCE_DIR / filename, data_path.parent / filename)
        print(f"refreshed: {data_path.parent.relative_to(ROOT)}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        raise SystemExit(f"error: {exc}")
