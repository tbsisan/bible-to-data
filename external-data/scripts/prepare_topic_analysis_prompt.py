#!/usr/bin/env python3
"""Build all artifacts for one self-contained topic-analysis prompt package."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


THRESHOLDS = ("0.20", "0.24", "0.26", "0.30")
SCRIPT_DIR = Path(__file__).resolve().parent


def run(command: list[str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--passage-id", required=True)
    parser.add_argument("--reference", required=True)
    parser.add_argument("--translation", default="TIB")
    parser.add_argument("--run-label", required=True)
    parser.add_argument("--response-dir", required=True, type=Path)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--filename-glob")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(
            "external-data/derived-untracked/micro-calibration/"
            "topic-analysis-prompt-packages"
        ),
    )
    parser.add_argument("--prompt-output", type=Path)
    parser.add_argument(
        "--cluster-python",
        type=Path,
        default=Path(".venv/bin/python"),
    )
    parser.add_argument(
        "--skip-reference-index-rebuild",
        action="store_true",
    )
    args = parser.parse_args()

    source = args.source or Path(
        "external-data/raw-untracked/micro-calibration/"
        f"{args.passage_id}--{args.translation}.md"
    )
    filename_glob = args.filename_glob or (
        f"{args.passage_id}--{args.translation}--"
        f"{args.run_label}--*--response.txt"
    )
    prefix = (
        f"{args.passage_id}--{args.translation}--{args.run_label}"
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    topics_path = args.output_dir / f"{prefix}--model-topics.json"
    cluster_paths = {
        threshold: args.output_dir / f"{prefix}--clusters-{threshold}.json"
        for threshold in THRESHOLDS
    }
    prompt_path = args.prompt_output or (
        args.output_dir / f"{prefix}--topic-analysis-openrouter-prompt.md"
    )
    manifest_path = args.output_dir / f"{prefix}--prompt-package-manifest.json"

    if not args.skip_reference_index_rebuild:
        run(
            [
                sys.executable,
                str(SCRIPT_DIR / "build_reference_topic_index.py"),
            ]
        )

    run(
        [
            sys.executable,
            str(SCRIPT_DIR / "extract_model_topics.py"),
            "--input-dir",
            str(args.response_dir),
            "--reference",
            args.reference,
            "--filename-glob",
            filename_glob,
            "--output",
            str(topics_path),
        ]
    )

    for threshold, output in cluster_paths.items():
        run(
            [
                str(args.cluster_python),
                str(SCRIPT_DIR / "cluster_model_topics_local.py"),
                "--input",
                str(topics_path),
                "--distance-threshold",
                threshold,
                "--output",
                str(output),
            ]
        )

    assembler_command = [
        sys.executable,
        str(SCRIPT_DIR / "assemble_topic_analysis_prompt.py"),
        "--source",
        str(source),
        "--topics",
        str(topics_path),
        "--reference",
        args.reference,
        "--translation",
        args.translation,
        "--run-label",
        args.run_label,
    ]
    for threshold, path in cluster_paths.items():
        assembler_command += ["--cluster", f"{threshold}={path}"]
    assembler_command += ["--output", str(prompt_path)]
    run(assembler_command)

    manifest = {
        "passage_id": args.passage_id,
        "reference": args.reference,
        "translation": args.translation,
        "run_label": args.run_label,
        "source": str(source),
        "response_dir": str(args.response_dir),
        "filename_glob": filename_glob,
        "topics": str(topics_path),
        "clusters": {
            threshold: str(path)
            for threshold, path in cluster_paths.items()
        },
        "prompt": str(prompt_path),
        "reference_index_rebuilt": not args.skip_reference_index_rebuild,
    }
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"wrote package manifest to {manifest_path}")
    print(f"prompt package ready at {prompt_path}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        print(
            f"error: package step failed with exit code {exc.returncode}",
            file=sys.stderr,
        )
        raise SystemExit(exc.returncode)
