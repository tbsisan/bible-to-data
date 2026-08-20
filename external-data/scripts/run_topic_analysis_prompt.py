#!/usr/bin/env python3
"""Compatibility CLI for the topic-analysis OpenRouter report contract."""

from openrouter_batch_runner import ROOT, RunnerDefaults, main


if __name__ == "__main__":
    main(
        RunnerDefaults(
            command_path="external-data/scripts/run_topic_analysis_prompt.py",
            description=(
                "Run a self-contained topic-analysis prompt against "
                "OpenRouter models."
            ),
            output_dir=(
                ROOT
                / "external-data"
                / "derived-untracked"
                / "micro-calibration"
                / "topic-analysis-openrouter-runs"
            ),
            validation_contract="topic-analysis",
            response_extension=".md",
            strip_prompt_suffix=True,
        )
    )
