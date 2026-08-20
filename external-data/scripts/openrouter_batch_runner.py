#!/usr/bin/env python3
"""Shared batch engine for sending assembled prompts to OpenRouter models."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import shlex
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import openrouter_transport as transport
from openrouter_validation import (
    CONTRACT_REQUIRED_SECTIONS,
    required_sections,
    validate_response,
)


ROOT = Path(__file__).resolve().parents[2]
TERMINAL_RESPONSE_STATUSES = {"complete", "needs_review"}
VALIDATION_CONTRACTS = CONTRACT_REQUIRED_SECTIONS


@dataclass(frozen=True)
class RunnerDefaults:
    command_path: str
    description: str
    output_dir: Path
    validation_contract: str
    response_extension: str
    strip_prompt_suffix: bool


def die(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(2)


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def write_json(path: Path, value: Any) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def copy_prompt_without_overwriting(
    source: Path,
    destination: Path,
    content: str,
) -> None:
    if destination.exists():
        existing = destination.read_text(encoding="utf-8")
        if existing != content:
            die(
                "refusing to overwrite a different saved prompt: "
                f"{destination}; choose another --run-label or --output-prefix"
            )
        return
    destination.write_text(content, encoding="utf-8")


def read_metadata(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError as exc:
        die(f"existing metadata is not valid JSON: {path}: {exc}")
    if not isinstance(value, dict):
        die(f"existing metadata must contain a JSON object: {path}")
    return value


def rerun_command(
    args: argparse.Namespace,
    defaults: RunnerDefaults,
    prompt_file: Path,
    output_prefix: str,
    model: str,
) -> str:
    command = [
        "python3",
        defaults.command_path,
        "--prompt-file",
        str(prompt_file),
        "--output-dir",
        str(args.output_dir),
        "--output-prefix",
        output_prefix,
        "--model",
        model,
        "--validation-contract",
        args.validation_contract,
    ]
    for section in args.required_section or []:
        command.extend(["--required-section", section])
    if args.model_catalog != transport.DEFAULT_MODEL_CATALOG:
        command.extend(["--model-catalog", str(args.model_catalog)])
    if args.temperature is not None:
        command.extend(["--temperature", f"{args.temperature:g}"])
    if args.thinking_effort:
        command.extend(["--thinking-effort", args.thinking_effort])
    if args.max_tokens is not None:
        command.extend(["--max-tokens", str(args.max_tokens)])
    if args.timeout != 300:
        command.extend(["--timeout", str(args.timeout)])
    command.extend(["--resume", "--run"])
    return shlex.join(command)


def selected_models(
    explicit_models: list[str] | None,
    tiers: list[str],
    catalog_path: Path,
    ranking_path: Path | None,
    top_models: int | None,
) -> tuple[str | None, list[str]]:
    catalog_generated_at: str | None = None
    tier_model_ids: list[str] = []
    ranked_model_ids: list[str] = []
    if tiers:
        catalog_generated_at, tier_model_ids = transport.tier_models(
            catalog_path,
            tiers,
        )
    if ranking_path:
        ranked_model_ids = transport.load_ranked_models(
            ranking_path,
            top_models,
        )
    models = list(
        dict.fromkeys(
            (explicit_models or []) + ranked_model_ids + tier_model_ids
        )
    )
    if not models:
        die(
            "provide at least one --model, --model-ranking, or --tier "
            "unless using --list-models"
        )
    return catalog_generated_at, models


def main(defaults: RunnerDefaults) -> None:
    parser = argparse.ArgumentParser(description=defaults.description)
    parser.add_argument(
        "--prompt-file",
        type=Path,
        help="Complete prompt file to send unchanged",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=defaults.output_dir,
        help=(
            "Directory for prompts, responses, raw provider JSON, and "
            f"metadata (default: {defaults.output_dir})"
        ),
    )
    parser.add_argument(
        "--output-prefix",
        help="Stable output base name; defaults from the prompt filename",
    )
    parser.add_argument(
        "--run-label",
        help="Optional label appended to the output prefix, such as cheap-models-1",
    )
    parser.add_argument(
        "--model",
        action="append",
        help="OpenRouter model ID; repeat to compare models",
    )
    parser.add_argument(
        "--tier",
        action="append",
        metavar="TIER[,TIER...]",
        help="Add all current Model Labs models in one or more price tiers",
    )
    parser.add_argument(
        "--model-ranking",
        type=Path,
        help=(
            "Ordered score/ranking JSON containing model_scores or models; "
            "combine with --top-models to select its leaders"
        ),
    )
    parser.add_argument(
        "--top-models",
        type=int,
        help="Use only the first N entries from --model-ranking",
    )
    parser.add_argument(
        "--model-catalog",
        type=Path,
        default=transport.DEFAULT_MODEL_CATALOG,
        help="Model Labs generated catalog path (or set MODEL_LABS_CATALOG)",
    )
    parser.add_argument(
        "--list-models",
        action="store_true",
        help="List catalog models, optionally filtered by --tier, and exit",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        help="Sampling temperature; omitted for known-incompatible models",
    )
    parser.add_argument(
        "--thinking-effort",
        help="OpenRouter reasoning effort (none, low, medium, high, etc.)",
    )
    parser.add_argument("--max-tokens", type=int, help="Maximum output tokens")
    parser.add_argument(
        "--timeout",
        type=int,
        default=300,
        help="Per-request wall-clock timeout in seconds (default: 300)",
    )
    parser.add_argument(
        "--concurrency",
        type=int,
        default=10,
        help="Maximum simultaneous requests (default: 10)",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Skip saved complete/needs-review reports and retry request errors",
    )
    parser.add_argument(
        "--validation-contract",
        choices=sorted(VALIDATION_CONTRACTS),
        default=defaults.validation_contract,
        help=(
            "Response-validation contract "
            f"(default: {defaults.validation_contract})"
        ),
    )
    parser.add_argument(
        "--required-section",
        action="append",
        help=(
            "Additional required Markdown heading; repeat as needed. "
            "This extends the selected validation contract."
        ),
    )
    parser.add_argument(
        "--run",
        action="store_true",
        help="Send the prompt to OpenRouter; default is a local dry run",
    )
    args = parser.parse_args()
    response_sections = required_sections(
        args.validation_contract,
        args.required_section,
    )

    tiers = transport.parse_tiers(args.tier)
    if args.list_models:
        transport.list_catalog_models(args.model_catalog, tiers)
        return
    if not args.prompt_file:
        die("--prompt-file is required unless using --list-models")
    if args.temperature is not None and not 0 <= args.temperature <= 2:
        die("--temperature must be between 0 and 2")
    if args.max_tokens is not None and args.max_tokens < 1:
        die("--max-tokens must be positive")
    if args.timeout < 1:
        die("--timeout must be positive")
    if args.concurrency < 1:
        die("--concurrency must be positive")
    if args.top_models is not None and args.top_models < 1:
        die("--top-models must be positive")
    if args.top_models is not None and not args.model_ranking:
        die("--top-models requires --model-ranking")
    if (
        args.run_label
        and transport.safe_slug(args.run_label) != args.run_label
    ):
        die("--run-label may contain only letters, digits, periods, underscores, and hyphens")

    catalog_generated_at, models = selected_models(
        args.model,
        tiers,
        args.model_catalog,
        args.model_ranking,
        args.top_models,
    )
    try:
        prompt = args.prompt_file.read_text(encoding="utf-8")
    except FileNotFoundError:
        die(f"prompt file not found: {args.prompt_file}")
    if not prompt.strip():
        die(f"prompt file is empty: {args.prompt_file}")

    prompt_sha256 = sha256_text(prompt)
    default_prefix = args.prompt_file.stem
    if defaults.strip_prompt_suffix:
        default_prefix = re.sub(r"-+prompt$", "", default_prefix)
    output_prefix = transport.safe_slug(
        args.output_prefix or default_prefix
    )
    if args.run_label:
        output_prefix += f"--{args.run_label}"

    args.output_dir.mkdir(parents=True, exist_ok=True)
    saved_prompt_path = args.output_dir / f"{output_prefix}--prompt.md"
    manifest_path = args.output_dir / f"{output_prefix}--manifest.json"
    copy_prompt_without_overwriting(
        args.prompt_file,
        saved_prompt_path,
        prompt,
    )

    parameter_support: dict[str, set[str] | None] = {}
    if args.temperature is not None:
        if args.model_catalog.exists():
            parameter_support = transport.supported_parameter_map(
                args.model_catalog
            )
            if catalog_generated_at is None:
                catalog_generated_at, _ = transport.load_model_catalog(
                    args.model_catalog,
                )
        else:
            print(
                "warning: model catalog not found; requested temperature will "
                "be sent without compatibility filtering",
                file=sys.stderr,
            )

    common_manifest = {
        "schema_version": 1,
        "prompt_source": str(args.prompt_file),
        "prompt_file": str(saved_prompt_path),
        "prompt_sha256": prompt_sha256,
        "output_prefix": output_prefix,
        "models": models,
        "model_tiers": tiers,
        "model_ranking": (
            str(args.model_ranking) if args.model_ranking else None
        ),
        "top_models": args.top_models,
        "model_catalog": str(args.model_catalog),
        "model_catalog_generated_at": catalog_generated_at,
        "requested_parameters": {
            "temperature": args.temperature,
            "thinking_effort": args.thinking_effort,
            "max_tokens": args.max_tokens,
            "timeout": args.timeout,
            "concurrency": args.concurrency,
        },
        "validation_contract": args.validation_contract,
        "required_sections": list(response_sections),
        "report_contract_sections": list(response_sections),
    }
    if not args.run:
        write_json(
            manifest_path,
            {
                **common_manifest,
                "status": "assembled",
                "assembled_at": utc_now(),
                "network_requests_made": False,
            },
        )
        print(f"ready: {saved_prompt_path}")
        print(f"manifest: {manifest_path}")
        print(f"models: {len(models)}")
        print("network requests: 0 (pass --run to send)")
        return

    models_to_run: list[str] = []
    results: dict[str, dict[str, Any]] = {}
    for model in models:
        stem = f"{output_prefix}--{transport.safe_slug(model)}"
        response_path = (
            args.output_dir
            / f"{stem}--response{defaults.response_extension}"
        )
        raw_path = args.output_dir / f"{stem}--raw-response.json"
        metadata_path = args.output_dir / f"{stem}--metadata.json"
        existing_metadata = read_metadata(metadata_path)
        existing_status = existing_metadata.get("status")
        has_existing_artifact = (
            response_path.exists()
            or raw_path.exists()
            or metadata_path.exists()
        )
        if not has_existing_artifact:
            models_to_run.append(model)
            continue
        if not args.resume:
            die(
                f"existing output found for {model}: {stem}; use --resume "
                "or choose another --run-label/--output-prefix"
            )
        if (
            existing_metadata.get("prompt_sha256")
            and existing_metadata["prompt_sha256"] != prompt_sha256
        ):
            die(
                f"cannot resume {model}: saved metadata has a different prompt SHA-256"
            )
        if (
            existing_metadata.get("validation_contract")
            and existing_metadata["validation_contract"]
            != args.validation_contract
        ):
            die(
                f"cannot resume {model}: saved metadata uses validation "
                f"contract {existing_metadata['validation_contract']!r}, "
                f"not {args.validation_contract!r}"
            )
        if (
            existing_metadata.get("required_sections") is not None
            and existing_metadata["required_sections"]
            != list(response_sections)
        ):
            die(
                f"cannot resume {model}: saved metadata uses different "
                "required sections"
            )
        if (
            existing_status in TERMINAL_RESPONSE_STATUSES
            and response_path.exists()
        ):
            existing_usage = existing_metadata.get("usage")
            results[model] = {
                "status": existing_status,
                "skipped_existing": True,
                "response_file": str(response_path),
                "raw_response_file": str(raw_path) if raw_path.exists() else None,
                "metadata_file": str(metadata_path),
                "usage": (
                    existing_usage
                    if isinstance(existing_usage, dict)
                    else {}
                ),
            }
            print(f"skipping_existing: {stem}")
            continue
        if existing_status == "request_error" and not response_path.exists():
            models_to_run.append(model)
            continue
        die(
            f"cannot safely resume ambiguous existing output for {model}: {stem}"
        )

    manifest: dict[str, Any] = {
        **common_manifest,
        "status": "running",
        "started_at": utc_now(),
        "network_requests_made": bool(models_to_run),
        "resume": args.resume,
        "results": results,
    }
    write_json(manifest_path, manifest)
    if models_to_run:
        print(
            f"sending {len(models_to_run)} prompt(s) to OpenRouter with "
            f"concurrency {min(args.concurrency, len(models_to_run))}",
            file=sys.stderr,
        )

    def run_model(model: str) -> tuple[str, dict[str, Any], str | None]:
        stem = f"{output_prefix}--{transport.safe_slug(model)}"
        response_path = (
            args.output_dir
            / f"{stem}--response{defaults.response_extension}"
        )
        raw_path = args.output_dir / f"{stem}--raw-response.json"
        metadata_path = args.output_dir / f"{stem}--metadata.json"
        model_temperature, temperature_omitted = (
            transport.temperature_for_model(
                args.temperature,
                model,
                parameter_support,
            )
        )
        started_at = utc_now()
        attempt_count = 0
        print(f"starting: {stem}", file=sys.stderr)
        try:
            while True:
                attempt_count += 1
                try:
                    content, usage, raw = (
                        transport.call_openrouter_with_deadline(
                            prompt=prompt,
                            model=model,
                            temperature=model_temperature,
                            thinking_effort=args.thinking_effort,
                            max_tokens=args.max_tokens,
                            timeout=args.timeout,
                        )
                    )
                    break
                except RuntimeError as exc:
                    if (
                        str(exc) != transport.MISSING_CONTENT_ERROR
                        or attempt_count >= 2
                    ):
                        raise
                    print(
                        f"retrying_missing_content: {stem}",
                        file=sys.stderr,
                    )
                    time.sleep(1)

            response_path.write_text(content, encoding="utf-8")
            write_json(raw_path, raw)
            validation = validate_response(
                content,
                args.validation_contract,
                response_sections,
            )
            status = "complete" if not validation["errors"] else "needs_review"
            metadata = {
                "status": status,
                "model": model,
                "prompt_source": str(args.prompt_file),
                "prompt_file": str(saved_prompt_path),
                "prompt_sha256": prompt_sha256,
                "response_file": str(response_path),
                "raw_response_file": str(raw_path),
                "temperature": model_temperature,
                "requested_temperature": args.temperature,
                "omitted_unsupported_parameters": (
                    ["temperature"] if temperature_omitted else []
                ),
                "thinking_effort": args.thinking_effort,
                "max_tokens": args.max_tokens,
                "timeout": args.timeout,
                "model_tiers": tiers,
                "model_catalog": str(args.model_catalog),
                "model_catalog_generated_at": catalog_generated_at,
                "attempt_count": attempt_count,
                "started_at": started_at,
                "finished_at": utc_now(),
                "usage": usage,
                "validation": validation,
                "validation_contract": args.validation_contract,
                "required_sections": list(response_sections),
            }
            write_json(metadata_path, metadata)
            result = {
                "status": status,
                "skipped_existing": False,
                "response_file": str(response_path),
                "raw_response_file": str(raw_path),
                "metadata_file": str(metadata_path),
                "usage": usage,
            }
            if status == "needs_review":
                return (
                    model,
                    result,
                    f"needs_review: {stem}: {'; '.join(validation['errors'])}",
                )
            return model, result, f"complete: {stem}"
        except Exception as exc:
            command = rerun_command(
                args,
                defaults,
                args.prompt_file,
                output_prefix,
                model,
            )
            write_json(
                metadata_path,
                {
                    "status": "request_error",
                    "model": model,
                    "prompt_source": str(args.prompt_file),
                    "prompt_file": str(saved_prompt_path),
                    "prompt_sha256": prompt_sha256,
                    "temperature": model_temperature,
                    "requested_temperature": args.temperature,
                    "omitted_unsupported_parameters": (
                        ["temperature"] if temperature_omitted else []
                    ),
                    "thinking_effort": args.thinking_effort,
                    "max_tokens": args.max_tokens,
                    "timeout": args.timeout,
                    "model_tiers": tiers,
                    "model_catalog": str(args.model_catalog),
                    "model_catalog_generated_at": catalog_generated_at,
                    "attempt_count": attempt_count,
                    "started_at": started_at,
                    "finished_at": utc_now(),
                    "error": str(exc),
                    "validation_contract": args.validation_contract,
                    "required_sections": list(response_sections),
                    "rerun_command": command,
                },
            )
            return (
                model,
                {
                    "status": "request_error",
                    "skipped_existing": False,
                    "metadata_file": str(metadata_path),
                    "rerun_command": command,
                    "usage": {},
                },
                f"request_error: {stem}: {exc}",
            )

    if models_to_run:
        with ThreadPoolExecutor(
            max_workers=min(args.concurrency, len(models_to_run)),
        ) as executor:
            futures = [
                executor.submit(run_model, model)
                for model in models_to_run
            ]
            for completed, future in enumerate(
                as_completed(futures),
                start=1,
            ):
                model, result, message = future.result()
                results[model] = result
                manifest["results"] = results
                write_json(manifest_path, manifest)
                print(f"{completed}/{len(models_to_run)} {message}")
                if result["status"] == "request_error":
                    print(f"  rerun: {result['rerun_command']}")

    statuses = [result["status"] for result in results.values()]
    if any(status == "request_error" for status in statuses):
        final_status = "partial"
    elif any(status == "needs_review" for status in statuses):
        final_status = "complete_with_review"
    else:
        final_status = "complete"
    invocation_entries = [
        transport.cost_report_entry(
            model,
            result["status"],
            result.get("usage"),
        )
        for model, result in results.items()
        if not result.get("skipped_existing")
    ]
    selected_entries = [
        transport.cost_report_entry(
            model,
            result["status"],
            result.get("usage"),
        )
        for model, result in results.items()
    ]
    cost_report = {
        "schema_version": 1,
        "generated_at": utc_now(),
        "currency": "USD",
        "cost_basis": "OpenRouter response usage.cost",
        "current_invocation": transport.cost_report_section(
            invocation_entries
        ),
        "selected_outputs": transport.cost_report_section(selected_entries),
        "limitations": [
            (
                "Requests that fail or time out without returning usage are "
                "not included in reported cost totals."
            ),
            (
                "If a missing-content response is retried, only attempts "
                "whose usage reached the runner can be included."
            ),
            (
                "BYOK provider charges are external to OpenRouter's reported "
                "cost."
            ),
        ],
    }
    cost_report_path = (
        args.output_dir / f"{output_prefix}--cost-report.json"
    )
    write_json(cost_report_path, cost_report)
    manifest.update(
        {
            "status": final_status,
            "finished_at": utc_now(),
            "results": results,
            "cost_report_file": str(cost_report_path),
            "cost_report": {
                "current_invocation": cost_report[
                    "current_invocation"
                ]["summary"],
                "selected_outputs": cost_report[
                    "selected_outputs"
                ]["summary"],
            },
        }
    )
    write_json(manifest_path, manifest)
    print(f"run status: {final_status}")
    transport.print_cost_report(
        cost_report["current_invocation"],
        label="this invocation",
    )
    if any(result.get("skipped_existing") for result in results.values()):
        selected_total = cost_report["selected_outputs"]["summary"][
            "total_cost_usd"
        ]
        print(
            "selected outputs total (including skipped existing): "
            f"${selected_total:.8f}"
        )
    print(f"cost report: {cost_report_path}")
    print(f"manifest: {manifest_path}")
