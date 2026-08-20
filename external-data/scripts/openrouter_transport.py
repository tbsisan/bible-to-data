#!/usr/bin/env python3
"""Shared OpenRouter transport, model-catalog, and parameter helpers."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


DEFAULT_MODEL_CATALOG = Path(
    os.environ.get(
        "MODEL_LABS_CATALOG",
        (
            Path.home()
            / "Projects"
            / "model-labs"
            / "external-data"
            / "derived"
            / "model-catalog"
            / "generated.json"
        ),
    )
).expanduser()
MODEL_TIERS = (
    "free",
    "negligible",
    "very_cheap",
    "cheap",
    "moderate",
    "pricey",
    "expensive",
)
MISSING_CONTENT_ERROR = (
    "OpenRouter response did not contain choices[0].message.content"
)


def die(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(2)


def safe_slug(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("_") or "unknown"


def classify_model_tier(input_cost: float, output_cost: float) -> str:
    """Match Model Labs' weighted-price tier boundaries."""
    if input_cost == 0 and output_cost == 0:
        return "free"
    weighted_cost = input_cost * 5 + output_cost
    if weighted_cost <= 0.97:
        return "negligible"
    if weighted_cost <= 2.75:
        return "very_cheap"
    if weighted_cost <= 3.9:
        return "cheap"
    if weighted_cost <= 7:
        return "moderate"
    if weighted_cost <= 15:
        return "pricey"
    return "expensive"


def load_model_catalog(path: Path) -> tuple[str, list[dict[str, Any]]]:
    try:
        catalog = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        die(f"missing required file: {path}")
    except json.JSONDecodeError as exc:
        die(f"model catalog is not valid JSON: {path}: {exc}")
    models = catalog.get("models")
    if not isinstance(models, list):
        die(f"model catalog has no models array: {path}")
    normalized = []
    for model in models:
        if not isinstance(model, dict) or not isinstance(
            model.get("modelId"), str
        ):
            continue
        try:
            input_cost = float(
                model.get("pricePerMillionInputTokens", 0)
            )
            output_cost = float(
                model.get("pricePerMillionOutputTokens", 0)
            )
        except (TypeError, ValueError):
            continue
        parameters = model.get("supportedParameters")
        normalized.append(
            {
                "display_name": str(
                    model.get("displayName", model["modelId"])
                ),
                "model_id": model["modelId"],
                "input_cost": input_cost,
                "output_cost": output_cost,
                "tier": classify_model_tier(input_cost, output_cost),
                "supported_parameters": (
                    parameters if isinstance(parameters, list) else None
                ),
            }
        )
    return str(catalog.get("generatedAt", "unknown")), normalized


def tier_models(path: Path, tiers: list[str]) -> tuple[str, list[str]]:
    generated_at, catalog = load_model_catalog(path)
    requested = set(tiers)
    return generated_at, [
        model["model_id"]
        for model in catalog
        if model["tier"] in requested
    ]


def load_ranked_models(path: Path, limit: int | None = None) -> list[str]:
    """Load ordered model IDs from a score/ranking JSON artifact."""
    try:
        source = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        die(f"missing required file: {path}")
    except json.JSONDecodeError as exc:
        die(f"model ranking is not valid JSON: {path}: {exc}")
    if not isinstance(source, dict):
        die(f"model ranking must contain a JSON object: {path}")

    entries = source.get("model_scores")
    if entries is None:
        entries = source.get("models")
    if not isinstance(entries, list):
        die(f"model ranking has no model_scores or models array: {path}")

    model_ids = []
    for index, entry in enumerate(entries):
        if isinstance(entry, str):
            model = entry
        elif isinstance(entry, dict) and isinstance(entry.get("model"), str):
            model = entry["model"]
        else:
            die(
                f"model ranking entry {index + 1} has no string model ID: "
                f"{path}"
            )
        if model.strip():
            model_ids.append(model.strip())
    model_ids = list(dict.fromkeys(model_ids))
    if not model_ids:
        die(f"model ranking contains no model IDs: {path}")
    return model_ids[:limit] if limit is not None else model_ids


def parse_tiers(values: list[str] | None) -> list[str]:
    """Accept repeated --tier flags and comma-separated tier lists."""
    tiers = [
        tier.strip()
        for value in values or []
        for tier in value.split(",")
        if tier.strip()
    ]
    invalid = sorted(set(tiers) - set(MODEL_TIERS))
    if invalid:
        die(
            f"unknown model tier(s): {', '.join(invalid)}; choose from: "
            f"{', '.join(MODEL_TIERS)}"
        )
    return list(dict.fromkeys(tiers))


def list_catalog_models(path: Path, tiers: list[str]) -> None:
    generated_at, catalog = load_model_catalog(path)
    requested = set(tiers)
    filtered = [
        model
        for model in catalog
        if not requested or model["tier"] in requested
    ]
    print(f"Model Labs catalog: {path} (generated {generated_at})")
    for model in filtered:
        print(
            f"{model['tier']}\t{model['model_id']}\t"
            f"{model['display_name']}\tinput=${model['input_cost']}/M\t"
            f"output=${model['output_cost']}/M"
        )


def reasoning_config(effort: str | None) -> dict[str, Any] | None:
    if not effort:
        return None
    normalized = effort.lower()
    if normalized in {"on", "true", "enabled", "yes"}:
        return {"enabled": True}
    if normalized in {"off", "false", "disabled", "no"}:
        return {"effort": "none"}
    return {"effort": effort}


def supported_parameter_map(
    catalog_path: Path,
) -> dict[str, set[str] | None]:
    """Map model IDs to supported parameters; None means unknown."""
    _, catalog = load_model_catalog(catalog_path)
    return {
        model["model_id"]: (
            set(model["supported_parameters"])
            if model["supported_parameters"] is not None
            else None
        )
        for model in catalog
    }


def temperature_for_model(
    requested_temperature: float | None,
    model: str,
    parameter_support: dict[str, set[str] | None],
) -> tuple[float | None, bool]:
    """Return temperature to send and whether it was omitted."""
    if requested_temperature is None:
        return None, False
    supported = parameter_support.get(model)
    if supported is not None and "temperature" not in supported:
        return None, True
    return requested_temperature, False


def _usage_number(
    usage: dict[str, Any],
    key: str,
    *,
    integer: bool = False,
) -> int | float | None:
    value = usage.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return int(value) if integer else float(value)


def cost_report_entry(
    model: str,
    status: str,
    usage: dict[str, Any] | None,
) -> dict[str, Any]:
    """Reduce OpenRouter usage to stable billing-report fields."""
    usage = usage if isinstance(usage, dict) else {}
    completion_details = usage.get("completion_tokens_details")
    if not isinstance(completion_details, dict):
        completion_details = {}
    prompt_details = usage.get("prompt_tokens_details")
    if not isinstance(prompt_details, dict):
        prompt_details = {}
    return {
        "model": model,
        "status": status,
        "prompt_tokens": _usage_number(
            usage,
            "prompt_tokens",
            integer=True,
        ),
        "completion_tokens": _usage_number(
            usage,
            "completion_tokens",
            integer=True,
        ),
        "reasoning_tokens": _usage_number(
            completion_details,
            "reasoning_tokens",
            integer=True,
        ),
        "cached_prompt_tokens": _usage_number(
            prompt_details,
            "cached_tokens",
            integer=True,
        ),
        "total_tokens": _usage_number(
            usage,
            "total_tokens",
            integer=True,
        ),
        # OpenRouter's usage.cost is the amount billed through OpenRouter.
        # Do not substitute upstream_inference_cost: a subsidized/free route
        # can expose a nonzero upstream cost while billing the user $0.
        "cost_usd": _usage_number(usage, "cost"),
        "is_byok": (
            usage.get("is_byok")
            if isinstance(usage.get("is_byok"), bool)
            else None
        ),
        "usage_reported": bool(usage),
    }


def summarize_cost_entries(
    entries: list[dict[str, Any]],
) -> dict[str, Any]:
    """Sum reported costs and tokens without estimating missing usage."""
    cost_values = [
        entry["cost_usd"]
        for entry in entries
        if isinstance(entry.get("cost_usd"), (int, float))
        and not isinstance(entry.get("cost_usd"), bool)
    ]

    def token_total(key: str) -> int:
        return sum(
            int(entry[key])
            for entry in entries
            if isinstance(entry.get(key), int)
            and not isinstance(entry.get(key), bool)
        )

    return {
        "request_count": len(entries),
        "usage_reported_count": sum(
            bool(entry.get("usage_reported")) for entry in entries
        ),
        "cost_reported_count": len(cost_values),
        "cost_unreported_count": len(entries) - len(cost_values),
        "byok_response_count": sum(
            entry.get("is_byok") is True for entry in entries
        ),
        "prompt_tokens": token_total("prompt_tokens"),
        "completion_tokens": token_total("completion_tokens"),
        "reasoning_tokens": token_total("reasoning_tokens"),
        "cached_prompt_tokens": token_total("cached_prompt_tokens"),
        "total_tokens": token_total("total_tokens"),
        "total_cost_usd": round(sum(cost_values), 12),
    }


def cost_report_section(
    entries: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "summary": summarize_cost_entries(entries),
        "models": entries,
    }


def print_cost_report(
    report: dict[str, Any],
    *,
    label: str = "this invocation",
) -> None:
    """Print a compact table of tokens and OpenRouter-reported billed cost."""
    summary = report["summary"]
    print(f"cost report ({label}):")
    if not report["models"]:
        print("  no OpenRouter requests completed")
    else:
        model_width = max(
            len("Model"),
            *(len(str(entry["model"])) for entry in report["models"]),
        )
        status_width = max(
            len("Status"),
            *(len(str(entry["status"])) for entry in report["models"]),
        )
        header = (
            f"  {'Model':<{model_width}}  "
            f"{'Status':<{status_width}}  "
            f"{'Prompt':>8}  {'Output':>8}  {'Total':>8}  "
            f"{'Cost (USD)':>12}"
        )
        print(header)
        print(f"  {'-' * (len(header) - 2)}")
    for entry in report["models"]:
        prompt_tokens = entry.get("prompt_tokens")
        completion_tokens = entry.get("completion_tokens")
        total_tokens = entry.get("total_tokens")
        cost = entry.get("cost_usd")
        cost_text = f"${cost:.8f}" if cost is not None else "unreported"
        print(
            f"  {entry['model']:<{model_width}}  "
            f"{entry['status']:<{status_width}}  "
            f"{prompt_tokens if prompt_tokens is not None else '?':>8}  "
            f"{completion_tokens if completion_tokens is not None else '?':>8}  "
            f"{total_tokens if total_tokens is not None else '?':>8}  "
            f"{cost_text:>12}"
        )
    if report["models"]:
        total_cost_text = f"${summary['total_cost_usd']:.8f}"
        print(
            f"  {'TOTAL':<{model_width}}  "
            f"{'':<{status_width}}  "
            f"{summary['prompt_tokens']:>8}  "
            f"{summary['completion_tokens']:>8}  "
            f"{summary['total_tokens']:>8}  "
            f"{total_cost_text:>12}"
        )
    else:
        print(f"  TOTAL spent=${summary['total_cost_usd']:.8f}")
    if summary["cost_unreported_count"]:
        print(
            "  warning: "
            f"{summary['cost_unreported_count']} request(s) had no reported "
            "cost and are excluded from the total"
        )
    if summary["byok_response_count"]:
        print(
            "  warning: BYOK provider charges are external to the "
            "OpenRouter-reported total"
        )


def call_openrouter(
    *,
    prompt: str,
    model: str,
    temperature: float | None,
    thinking_effort: str | None,
    max_tokens: int | None,
    timeout: int,
) -> tuple[str, dict[str, Any], dict[str, Any]]:
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY is not set")
    payload: dict[str, Any] = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
    }
    if temperature is not None:
        payload["temperature"] = temperature
    reasoning = reasoning_config(thinking_effort)
    if reasoning is not None:
        payload["reasoning"] = reasoning
    if max_tokens is not None:
        payload["max_tokens"] = max_tokens

    request = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/tbsisan/bible-to-data",
            "X-Title": "Bible to Data",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"OpenRouter returned HTTP {exc.code}: {body}"
        ) from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"OpenRouter request failed: {exc}") from exc

    try:
        response_body = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            f"OpenRouter returned invalid JSON: {exc.msg}"
        ) from exc
    content = (
        response_body.get("choices", [{}])[0]
        .get("message", {})
        .get("content")
    )
    if not isinstance(content, str):
        raise RuntimeError(MISSING_CONTENT_ERROR)
    usage = response_body.get("usage", {})
    return (
        content,
        usage if isinstance(usage, dict) else {},
        response_body,
    )


def call_openrouter_with_deadline(
    *,
    prompt: str,
    model: str,
    temperature: float | None,
    thinking_effort: str | None,
    max_tokens: int | None,
    timeout: int,
) -> tuple[str, dict[str, Any], dict[str, Any]]:
    """Apply a killable wall-clock deadline to the complete request."""
    request_args = {
        "prompt": prompt,
        "model": model,
        "temperature": temperature,
        "thinking_effort": thinking_effort,
        "max_tokens": max_tokens,
        "timeout": timeout,
    }
    try:
        completed = subprocess.run(
            [
                sys.executable,
                str(Path(__file__).resolve()),
                "--internal-openrouter-call",
            ],
            input=json.dumps(request_args),
            text=True,
            capture_output=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(
            f"OpenRouter request exceeded the {timeout}-second "
            "wall-clock timeout"
        ) from exc
    try:
        payload = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        detail = (
            completed.stderr.strip()
            or completed.stdout.strip()
            or f"child exited with code {completed.returncode}"
        )
        raise RuntimeError(
            f"OpenRouter request worker failed: {detail}"
        ) from exc
    if not completed.returncode:
        return payload["content"], payload["usage"], payload["raw"]
    raise RuntimeError(
        str(payload.get("error", "OpenRouter request worker failed"))
    )


def internal_openrouter_call() -> None:
    """Child-process entry point used for the killable request deadline."""
    try:
        request_args = json.loads(sys.stdin.read())
        content, usage, raw = call_openrouter(**request_args)
        print(
            json.dumps(
                {"content": content, "usage": usage, "raw": raw},
                ensure_ascii=False,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": str(exc)}))
        raise SystemExit(1)


if __name__ == "__main__":
    if sys.argv[1:] == ["--internal-openrouter-call"]:
        internal_openrouter_call()
    else:
        die("this module is an internal transport helper")
