#!/usr/bin/env python3
"""Canonical CLI for assembled prompts with selectable validation contracts."""

from openrouter_batch_runner import ROOT, RunnerDefaults, main


if __name__ == "__main__":
    main(
        RunnerDefaults(
            command_path="external-data/scripts/run_openrouter_prompt.py",
            description=(
                "Run an assembled prompt against OpenRouter models with a "
                "selectable response-validation contract."
            ),
            output_dir=(
                ROOT
                / "external-data"
                / "derived-untracked"
                / "openrouter-runs"
            ),
            validation_contract="none",
            response_extension=".md",
            strip_prompt_suffix=True,
        )
    )
