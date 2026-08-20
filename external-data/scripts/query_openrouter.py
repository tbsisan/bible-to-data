#!/usr/bin/env python3
"""Compatibility CLI for arbitrary, nonempty OpenRouter responses."""

from openrouter_batch_runner import ROOT, RunnerDefaults, main


if __name__ == "__main__":
    main(
        RunnerDefaults(
            command_path="external-data/scripts/query_openrouter.py",
            description=(
                "Send an arbitrary assembled prompt to one or more "
                "OpenRouter models."
            ),
            output_dir=(
                ROOT
                / "external-data"
                / "derived-untracked"
                / "openrouter-runs"
            ),
            validation_contract="none",
            response_extension=".txt",
            strip_prompt_suffix=False,
        )
    )
