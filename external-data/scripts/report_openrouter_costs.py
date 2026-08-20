#!/usr/bin/env python3
"""Print a saved OpenRouter run's cost table without making requests."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from openrouter_transport import (
    cost_report_entry,
    cost_report_section,
    print_cost_report,
)


ARTIFACT_SUFFIXES = (
    "--prompt.md",
    "--manifest.json",
    "--cost-report.json",
)


def die(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(2)


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        die(f"file not found: {path}")
    except json.JSONDecodeError as exc:
        die(f"invalid JSON in {path}: {exc}")
    if not isinstance(value, dict):
        die(f"expected a JSON object in {path}")
    return value


def artifact_prefix(path: Path) -> tuple[Path, str]:
    for suffix in ARTIFACT_SUFFIXES:
        if path.name.endswith(suffix):
            return path.parent, path.name.removesuffix(suffix)
    die(
        "run artifact must end in --prompt.md, --manifest.json, or "
        "--cost-report.json"
    )
    raise AssertionError("unreachable")


def report_from_saved_cost(
    path: Path,
    scope: str,
) -> dict[str, Any]:
    report = read_json(path)
    section = report.get(scope)
    if (
        not isinstance(section, dict)
        or not isinstance(section.get("summary"), dict)
        or not isinstance(section.get("models"), list)
    ):
        die(f"{path} does not contain a valid {scope!r} cost section")
    return section


def metadata_paths(
    output_dir: Path,
    prefix: str,
) -> list[Path]:
    filename_prefix = f"{prefix}--"
    return sorted(
        path
        for path in output_dir.iterdir()
        if path.is_file()
        and path.name.startswith(filename_prefix)
        and path.name.endswith("--metadata.json")
    )


def ordered_metadata_paths(
    output_dir: Path,
    prefix: str,
    paths: list[Path],
) -> list[Path]:
    manifest_path = output_dir / f"{prefix}--manifest.json"
    if not manifest_path.exists():
        return paths
    manifest = read_json(manifest_path)
    models = manifest.get("models")
    if not isinstance(models, list) or not all(
        isinstance(model, str) for model in models
    ):
        return paths
    by_model: dict[str, Path] = {}
    for path in paths:
        metadata = read_json(path)
        model = metadata.get("model")
        if isinstance(model, str):
            by_model[model] = path
    ordered = [by_model[model] for model in models if model in by_model]
    ordered_set = set(ordered)
    return ordered + [path for path in paths if path not in ordered_set]


def report_from_metadata(
    output_dir: Path,
    prefix: str,
) -> dict[str, Any]:
    try:
        paths = metadata_paths(output_dir, prefix)
    except FileNotFoundError:
        die(f"output directory not found: {output_dir}")
    if not paths:
        die(
            f"no {prefix}--*--metadata.json files found in {output_dir}"
        )
    paths = ordered_metadata_paths(output_dir, prefix, paths)
    entries: list[dict[str, Any]] = []
    for path in paths:
        metadata = read_json(path)
        model = metadata.get("model")
        status = metadata.get("status")
        usage = metadata.get("usage")
        if not isinstance(model, str) or not model:
            die(f"metadata has no model ID: {path}")
        entries.append(
            cost_report_entry(
                model,
                str(status or "unknown"),
                usage if isinstance(usage, dict) else {},
            )
        )
    return cost_report_section(entries)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "run_artifact",
        type=Path,
        help=(
            "Saved --prompt.md, --manifest.json, or --cost-report.json "
            "belonging to the run"
        ),
    )
    parser.add_argument(
        "--scope",
        choices=("selected_outputs", "current_invocation"),
        default="selected_outputs",
        help=(
            "Section to show when a saved cost report exists "
            "(default: selected_outputs)"
        ),
    )
    args = parser.parse_args()

    output_dir, prefix = artifact_prefix(args.run_artifact)
    saved_cost_path = output_dir / f"{prefix}--cost-report.json"
    if saved_cost_path.exists():
        section = report_from_saved_cost(saved_cost_path, args.scope)
        source = saved_cost_path
        label = args.scope.replace("_", " ")
    else:
        section = report_from_metadata(output_dir, prefix)
        source = output_dir
        label = "saved metadata"

    print_cost_report(section, label=label)
    print(f"source: {source}")
    print("network requests: 0")


if __name__ == "__main__":
    main()
