#!/usr/bin/env python3
"""Run the Bible-to-Data Luke pilot against one or more OpenRouter models.

The script deliberately keeps source envelopes and unreviewed outputs local-only.
It defaults to dry-run; pass --run to make network requests.
"""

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
from pathlib import Path
from typing import Any

from openrouter_transport import (
    DEFAULT_MODEL_CATALOG,
    MISSING_CONTENT_ERROR,
    call_openrouter_with_deadline,
    cost_report_entry,
    cost_report_section,
    list_catalog_models,
    load_ranked_models,
    parse_tiers,
    print_cost_report,
    safe_slug,
    supported_parameter_map,
    temperature_for_model,
    tier_models,
)


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUTS = ROOT / "external-data" / "raw-untracked" / "luke-pilot"
DEFAULT_OUTPUTS = ROOT / "external-data" / "derived-untracked" / "luke-pilot"
PROMPT_PATH = ROOT / "pilot-kit" / "extraction-prompt.md"
TEACHING_VALIDITY_RULES_PATH = ROOT / "pilot-kit" / "teaching-validity-rules.md"
SCHEMA_PATH = ROOT / "schema-v3.md"
TOPIC_EXAMPLES_PATH = ROOT / "taxonomy" / "topics.md"
CONVEYANCE_PATH = ROOT / "taxonomy" / "conveyance.md"
COVENANTAL_SETTING_LABELS = {
    "Creation",
    "Noahic covenant",
    "Abrahamic covenant",
    "Sinai covenant",
    "Davidic covenant",
    "New covenant",
    "No specific covenant identified",
    "Implicit or disputed covenantal setting",
}
CONFIDENCE_LEVELS = {"high", "medium-high", "medium", "medium-low", "low"}
CONTRAST_POLARITIES = {"virtue", "vice", "positive counterpart", "negative counterpart"}
CONTRAST_BASES = {"explicit", "contextual"}
REQUIRED_FIELDS = {
    "version": str,
    "book": str,
    "testament": str,
    "reference": str,
    "chapter_start": int,
    "verse_start": int,
    "chapter_end": int,
    "verse_end": int,
    "speaker": str,
    "summary": str,
    "topics": list,
    "virtues": list,
    "vices": list,
    "teachings": list,
    "themes": list,
    "conveyances_present": list,
}
PILOT_PASSAGES = {
    "luke-10-25-37": ("Luke 10:25-37", "Good Samaritan"),
    "luke-12-13-34": ("Luke 12:13-34", "Rich Fool, treasure, and anxiety"),
    "luke-15-11-32": ("Luke 15:11-32", "Prodigal Son"),
}
TERMINAL_RESPONSE_STATUSES = {"valid", "needs_review"}


def die(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(2)


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        die(f"missing required file: {path}")
    raise AssertionError("unreachable")


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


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


def demote_markdown_headings(text: str, levels: int = 2) -> str:
    """Nest a standalone Markdown document cleanly inside the prompt."""
    def replace(match: re.Match[str]) -> str:
        heading = match.group(1)
        return f"{'#' * min(6, len(heading) + levels)}{match.group(2)}"

    return re.sub(r"(?m)^(#{1,6})(\s+.*)$", replace, text)


def strip_reference_preamble(text: str) -> str:
    """Keep a reference document's title and sections, not its human-facing preamble."""
    title = re.search(r"(?m)^#\s+.*$", text)
    first_section = re.search(r"(?m)^##\s+.*$", text)
    if not title or not first_section or first_section.start() <= title.end():
        return text
    return f"{text[:title.end()]}\n\n{text[first_section.start():]}"


def normalized_moral_label(value: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", value.lower())).strip()


def validate_moral_records(
    record: dict[str, Any], field: str, label_field: str, errors: list[str],
) -> set[str]:
    values = record.get(field, [])
    if not isinstance(values, list):
        return set()
    labels: set[str] = set()
    for index, value in enumerate(values):
        prefix = f"{field}[{index}]"
        if not isinstance(value, dict):
            errors.append(f"{prefix} must be an object")
            continue
        passage_field = f"passage_{label_field}"
        passage_value = value.get(passage_field)
        if not isinstance(passage_value, str) or not passage_value.strip():
            errors.append(f"{prefix}.{passage_field} must be a non-empty string")
        applies_to = value.get("applies_to")
        if applies_to is not None and (not isinstance(applies_to, str) or not applies_to.strip()):
            errors.append(f"{prefix}.applies_to must be a non-empty string when present")
        sense = value.get("sense")
        if not isinstance(sense, str) or not sense.strip():
            errors.append(f"{prefix}.sense must be a non-empty string")
        if "notes" in value and not isinstance(value["notes"], str):
            errors.append(f"{prefix}.notes must be a string")
        label = value.get(label_field)
        if not isinstance(label, str) or not label.strip():
            errors.append(f"{prefix}.{label_field} must be a non-empty string")
        else:
            normalized = normalized_moral_label(label)
            if normalized in labels:
                errors.append(f"{prefix}.{label_field} duplicates another {label_field}")
            labels.add(normalized)
            if re.search(r"(?:\s\b(?:and|or)\b\s|[,;/&])", label, flags=re.IGNORECASE):
                errors.append(f"{prefix}.{label_field} must name one quality, not combine several")
        contrasts = value.get("contrasted_with", [])
        if not isinstance(contrasts, list):
            errors.append(f"{prefix}.contrasted_with must be an array")
        else:
            for contrast_index, contrast in enumerate(contrasts):
                contrast_prefix = f"{prefix}.contrasted_with[{contrast_index}]"
                if not isinstance(contrast, dict):
                    errors.append(f"{contrast_prefix} must be an object")
                    continue
                if not isinstance(contrast.get("label"), str) or not contrast["label"].strip():
                    errors.append(f"{contrast_prefix}.label must be a non-empty string")
                if contrast.get("polarity") not in CONTRAST_POLARITIES:
                    errors.append(
                        f"{contrast_prefix}.polarity must be virtue, vice, positive counterpart, or negative counterpart"
                    )
                if contrast.get("basis") not in CONTRAST_BASES:
                    errors.append(f"{contrast_prefix}.basis must be explicit or contextual")
                contrast_evidence = contrast.get("evidence")
                if (
                    not isinstance(contrast_evidence, list)
                    or not contrast_evidence
                    or not all(isinstance(item, str) and item.strip() for item in contrast_evidence)
                ):
                    errors.append(f"{contrast_prefix}.evidence must be a non-empty string array")
        evidence = value.get("evidence")
        if not isinstance(evidence, list) or not evidence or not all(isinstance(item, str) and item.strip() for item in evidence):
            errors.append(f"{prefix}.evidence must be a non-empty string array")
        if value.get("confidence") not in CONFIDENCE_LEVELS:
            errors.append(f"{prefix}.confidence must be high, medium-high, medium, medium-low, or low")
    return labels


def rerun_command(
    args: argparse.Namespace, input_path: Path, model: str, using_assembled_prompt: bool,
) -> str:
    """Build a one-model command that preserves the failed request's settings."""
    command = [
        "python3",
        "external-data/scripts/run_luke_pilot.py",
        "--assembled-prompt" if using_assembled_prompt else "--input-file",
        str(input_path),
        "--model",
        model,
    ]
    if args.output_dir:
        command.extend(["--output-dir", str(args.output_dir)])
    if not using_assembled_prompt and args.prompt_file != PROMPT_PATH:
        command.extend(["--prompt-file", str(args.prompt_file)])
    if args.run_label:
        command.extend(["--run-label", args.run_label])
    if args.source_text_format:
        command.extend(["--source-text-format", args.source_text_format])
    if args.model_catalog != DEFAULT_MODEL_CATALOG:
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


def parse_envelope(path: Path) -> dict[str, str]:
    return parse_envelope_text(read(path), path)


def parse_envelope_text(text: str, path: Path) -> dict[str, str]:
    source_match = re.search(r"(?m)^#{1,6}\s+Source text\s*$", text)
    if not source_match:
        die(f"{path}: expected a 'Source text' section")

    header = text[:source_match.start()]
    remainder = text[source_match.end():]
    notes_match = re.search(r"(?m)^#{1,6}\s+Source notes\s*$", remainder)
    source_text = remainder[:notes_match.start()] if notes_match else remainder
    metadata: dict[str, str] = {}
    for line in header.splitlines():
        if ":" not in line or line.lstrip().startswith("#"):
            continue
        key, value = line.split(":", 1)
        metadata[key.strip()] = value.strip()

    missing = [key for key in ("id", "reference", "translation", "source_url", "license_or_terms") if not metadata.get(key)]
    if missing:
        die(f"{path}: missing envelope metadata: {', '.join(missing)}")
    if not source_text.strip() or "[Paste the complete authorized text here.]" in source_text:
        die(f"{path}: source text has not been supplied")
    return {**metadata, "source_text": source_text.strip(), "raw_envelope": text}


def parse_assembled_prompt(path: Path) -> tuple[dict[str, str], str]:
    """Read a reviewed prompt unchanged and recover its embedded source metadata."""
    prompt = read(path)
    tagged = re.search(
        r"(?s)<source_envelope>\s*(.*?)\s*</source_envelope>",
        prompt,
    )
    if tagged:
        return parse_envelope_text(tagged.group(1), path), prompt

    matches = list(re.finditer(r"(?m)^#{1,6}\s+Pilot source input\s*$", prompt))
    if not matches:
        die(f"{path}: assembled prompt does not contain a Pilot source input envelope")
    envelope_text = prompt[matches[-1].start():]
    return parse_envelope_text(envelope_text, path), prompt


def build_prompt(envelope: dict[str, str], template_path: Path = PROMPT_PATH) -> str:
    template = read(template_path)
    schema = demote_markdown_headings(strip_reference_preamble(read(SCHEMA_PATH)))
    topic_examples = "\n".join(re.findall(
        r"(?m)^- `[^`\n]+`\s*$", read(TOPIC_EXAMPLES_PATH),
    ))
    if not topic_examples:
        die(f"no topic examples found in {TOPIC_EXAMPLES_PATH}")
    conveyance = demote_markdown_headings(
        strip_reference_preamble(read(CONVEYANCE_PATH)), levels=3,
    )
    source_envelope = demote_markdown_headings(envelope["raw_envelope"])
    substitutions = {
        "[Paste the current contents of schema-v3.md here.]": schema,
        "[Paste the current contents of taxonomy/topics.md here.]": topic_examples,
        "[Paste the current contents of taxonomy/conveyance.md here.]": conveyance,
        "[Paste one completed source input file here.]": source_envelope,
        "{{SCHEMA_V3}}": schema,
        "{{TEACHING_VALIDITY_RULES}}": read(TEACHING_VALIDITY_RULES_PATH),
        "{{TOPIC_TAXONOMY}}": topic_examples,
        "{{TOPIC_EXAMPLES}}": topic_examples,
        "{{CONVEYANCE_TAXONOMY}}": conveyance,
        "{{SOURCE_ENVELOPE}}": source_envelope,
    }
    for marker, value in substitutions.items():
        template = template.replace(marker, value)
    return template


def approved_conveyance_values() -> tuple[set[str], set[str]]:
    conveyance = read(CONVEYANCE_PATH)
    categories = set(re.findall(r"^\d+\. `([^`]+)` —", conveyance, flags=re.MULTILINE))
    subtype_section = conveyance.split("## Approved subtypes", 1)[-1]
    subtypes = set(re.findall(r"^- `([^`]+)`", subtype_section, flags=re.MULTILINE))
    return categories, subtypes


def initialize_envelope(inputs_dir: Path, passage_id: str, translation: str) -> Path:
    try:
        reference, title = PILOT_PASSAGES[passage_id]
    except KeyError:
        choices = ", ".join(PILOT_PASSAGES)
        die(f"unknown passage ID {passage_id!r}; choose one of: {choices}")
    output_path = inputs_dir / f"{passage_id}--{safe_slug(translation)}.md"
    if output_path.exists():
        die(f"refusing to overwrite existing envelope: {output_path}")
    inputs_dir.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        "# Pilot source input\n\n"
        f"id: {passage_id}\n"
        f"reference: {reference}\n"
        f"pericope_title: {title}\n"
        f"translation: {translation}\n"
        "source_url: \n"
        "accessed_on: \n"
        "license_or_terms: \n\n"
        "## Source text\n\n"
        "[Paste the complete authorized text here.]\n\n"
        "## Source notes\n\n"
        "[State any heading, footnote, variant note, or boundary decision that materially affects extraction.]\n",
        encoding="utf-8",
    )
    return output_path


def normalize_json_response(text: str) -> tuple[str, list[str]]:
    """Remove one outer Markdown JSON fence without changing JSON content."""
    match = re.fullmatch(r"\s*```(?:json)?[ \t]*\n?(.*?)\n?```\s*", text, flags=re.IGNORECASE | re.DOTALL)
    if match:
        return match.group(1), ["stripped_outer_json_code_fence"]
    return text, []


def validate_record(text: str) -> tuple[dict[str, Any] | None, list[str], list[str]]:
    try:
        record = json.loads(text)
    except json.JSONDecodeError as exc:
        return None, [f"invalid JSON: {exc.msg} (line {exc.lineno}, column {exc.colno})"], []
    if not isinstance(record, dict):
        return None, ["response JSON must be one object"], []
    normalizations = []
    raw_teachings = record.get("teachings")
    if isinstance(raw_teachings, list):
        for index, teaching in enumerate(raw_teachings):
            if isinstance(teaching, dict) and isinstance(teaching.get("conveyance_subtype"), str) and not teaching["conveyance_subtype"].strip():
                teaching["conveyance_subtype"] = None
                normalizations.append(f"teachings[{index}].conveyance_subtype: empty string normalized to null")
    errors = []
    for key, expected_type in REQUIRED_FIELDS.items():
        value = record.get(key)
        if key not in record:
            errors.append(f"missing required field: {key}")
        elif not isinstance(value, expected_type) or (expected_type is int and isinstance(value, bool)):
            errors.append(f"{key} must be {expected_type.__name__}")
    if record.get("testament") not in {"OT", "NT"}:
        errors.append("testament must be OT or NT")
    covenantal_setting = record.get("covenantal_setting")
    if covenantal_setting is not None:
        if not isinstance(covenantal_setting, dict):
            errors.append("covenantal_setting must be an object")
        else:
            labels = covenantal_setting.get("labels")
            evidence = covenantal_setting.get("evidence")
            confidence = covenantal_setting.get("confidence")
            if not isinstance(labels, list) or not labels or not all(isinstance(label, str) for label in labels):
                errors.append("covenantal_setting.labels must be a non-empty string array")
            elif any(label not in COVENANTAL_SETTING_LABELS for label in labels):
                errors.append("covenantal_setting.labels must use approved labels")
            if not isinstance(evidence, list) or not evidence or not all(isinstance(item, str) for item in evidence):
                errors.append("covenantal_setting.evidence must be a non-empty string array")
            if confidence not in CONFIDENCE_LEVELS:
                errors.append("covenantal_setting.confidence must be high, medium-high, medium, medium-low, or low")
    approved_categories, approved_subtypes = approved_conveyance_values()
    topics = record.get("topics", [])
    if not isinstance(topics, list):
        errors.append("topics must be a string array")
    else:
        normalized_topics: set[str] = set()
        for index, topic in enumerate(topics):
            if not isinstance(topic, str) or not topic.strip():
                errors.append(f"topics[{index}] must be a non-empty string")
                continue
            normalized = re.sub(r"\s+", " ", topic).strip().casefold()
            if normalized in normalized_topics:
                errors.append(f"topics[{index}] duplicates another topic")
            normalized_topics.add(normalized)
    virtue_labels = validate_moral_records(record, "virtues", "virtue", errors)
    vice_labels = validate_moral_records(record, "vices", "vice", errors)
    moral_labels = virtue_labels | vice_labels
    if not isinstance(record.get("conveyances_present", []), list) or not all(isinstance(item, str) for item in record.get("conveyances_present", [])):
        errors.append("conveyances_present must be a string array")
    else:
        for conveyance in record.get("conveyances_present", []):
            if conveyance not in approved_categories:
                errors.append(f"conveyances_present contains unapproved category: {conveyance!r}")
    teachings = record.get("teachings", [])
    teaching_values: set[str] = set()
    if isinstance(teachings, list):
        for index, teaching in enumerate(teachings):
            if not isinstance(teaching, dict):
                errors.append(f"teachings[{index}] must be an object")
                continue
            for key in ("teaching", "passage_teaching", "conveyance", "confidence"):
                if key not in teaching:
                    errors.append(f"teachings[{index}] missing {key}")
            passage_teaching = teaching.get("passage_teaching")
            if not isinstance(passage_teaching, str) or not passage_teaching.strip():
                errors.append(f"teachings[{index}].passage_teaching must be a non-empty string")
            teaching_labels = teaching.get("teaching")
            if not isinstance(teaching_labels, list) or not teaching_labels or not all(isinstance(label, str) and label.strip() for label in teaching_labels):
                errors.append(f"teachings[{index}].teaching must be a non-empty string array")
            else:
                for label_index, label in enumerate(teaching_labels):
                    teaching_values.add(label)
                    normalized = normalized_moral_label(label)
                    if normalized in moral_labels:
                        errors.append(
                            f"teachings[{index}].teaching[{label_index}] repeats a bare virtue or vice label; transform it into a complete lesson"
                        )
                        continue
                    parts = [
                        normalized_moral_label(part)
                        for part in re.split(r"\s+\b(?:and|or)\b\s+|[,;/&]+", label, flags=re.IGNORECASE)
                        if normalized_moral_label(part)
                    ]
                    if len(parts) > 1 and all(part in moral_labels for part in parts):
                        errors.append(
                            f"teachings[{index}].teaching[{label_index}] only combines virtue or vice labels; transform them into a complete lesson"
                        )
            if teaching.get("conveyance") not in approved_categories:
                errors.append(f"teachings[{index}].conveyance must be an approved category")
            subtype = teaching.get("conveyance_subtype")
            if subtype is not None and subtype not in approved_subtypes:
                errors.append(f"teachings[{index}].conveyance_subtype must be approved or proposed")
            if teaching.get("confidence") not in CONFIDENCE_LEVELS:
                errors.append(f"teachings[{index}].confidence must be high, medium-high, medium, medium-low, or low")
    themes = record.get("themes", [])
    if isinstance(themes, list):
        if len(themes) > 3:
            errors.append("themes must contain no more than three entries")
        normalized_theme_titles: set[str] = set()
        exact_topics = {
            topic
            for topic in topics
            if isinstance(topic, str) and topic.strip()
        } if isinstance(topics, list) else set()
        normalized_topic_labels = {
            re.sub(r"\s+", " ", topic).strip().casefold()
            for topic in exact_topics
        }
        normalized_teaching_values = {
            re.sub(r"\s+", " ", teaching).strip().casefold()
            for teaching in teaching_values
        }
        for index, theme in enumerate(themes):
            prefix = f"themes[{index}]"
            if not isinstance(theme, dict):
                errors.append(f"{prefix} must be an object")
                continue
            for key in (
                "theme",
                "description",
                "supporting_topics",
                "supporting_teachings",
                "evidence",
                "confidence",
            ):
                if key not in theme:
                    errors.append(f"{prefix} missing {key}")
            title = theme.get("theme")
            if not isinstance(title, str) or not title.strip():
                errors.append(f"{prefix}.theme must be a non-empty string")
            else:
                normalized_title = re.sub(r"\s+", " ", title).strip().casefold()
                if normalized_title in normalized_theme_titles:
                    errors.append(f"{prefix}.theme duplicates another theme")
                normalized_theme_titles.add(normalized_title)
                if normalized_title in normalized_topic_labels:
                    errors.append(f"{prefix}.theme must not repeat a topic label")
                if normalized_title in normalized_teaching_values:
                    errors.append(f"{prefix}.theme must not repeat a teaching")
            description = theme.get("description")
            if not isinstance(description, str) or not description.strip():
                errors.append(f"{prefix}.description must be a non-empty string")
            supporting_topics = theme.get("supporting_topics")
            supporting_teachings = theme.get("supporting_teachings")
            valid_supporting_topics: list[str] = []
            valid_supporting_teachings: list[str] = []
            if not isinstance(supporting_topics, list) or not all(
                isinstance(value, str) and value.strip()
                for value in supporting_topics
            ):
                errors.append(f"{prefix}.supporting_topics must be a string array")
            else:
                if len(supporting_topics) != len(set(supporting_topics)):
                    errors.append(f"{prefix}.supporting_topics must not contain duplicates")
                for value in supporting_topics:
                    if value not in exact_topics:
                        errors.append(
                            f"{prefix}.supporting_topics contains a value not present in topics: {value!r}"
                        )
                    else:
                        valid_supporting_topics.append(value)
            if not isinstance(supporting_teachings, list) or not all(
                isinstance(value, str) and value.strip()
                for value in supporting_teachings
            ):
                errors.append(f"{prefix}.supporting_teachings must be a string array")
            else:
                if len(supporting_teachings) != len(set(supporting_teachings)):
                    errors.append(f"{prefix}.supporting_teachings must not contain duplicates")
                for value in supporting_teachings:
                    if value not in teaching_values:
                        errors.append(
                            f"{prefix}.supporting_teachings contains a value not present in teachings[].teaching: {value!r}"
                        )
                    else:
                        valid_supporting_teachings.append(value)
            if len(valid_supporting_topics) + len(valid_supporting_teachings) < 2:
                errors.append(
                    f"{prefix} must cite at least two valid values across supporting_topics and supporting_teachings"
                )
            evidence = theme.get("evidence")
            if not isinstance(evidence, list) or not evidence or not all(
                isinstance(value, str) and value.strip()
                for value in evidence
            ):
                errors.append(f"{prefix}.evidence must be a non-empty string array")
            if theme.get("confidence") not in CONFIDENCE_LEVELS:
                errors.append(f"{prefix}.confidence must be high, medium-high, medium, medium-low, or low")
    proposals = record.get("taxonomy_proposals")
    if proposals is not None:
        if not isinstance(proposals, dict):
            errors.append("taxonomy_proposals must be an object")
        else:
            for key in ("conveyance_categories", "conveyance_subtypes"):
                candidates = proposals.get(key, [])
                if not isinstance(candidates, list):
                    errors.append(f"taxonomy_proposals.{key} must be an array")
                    continue
                for index, candidate in enumerate(candidates):
                    if not isinstance(candidate, dict) or not isinstance(candidate.get("label"), str) or not isinstance(candidate.get("rationale"), str):
                        errors.append(f"taxonomy_proposals.{key}[{index}] must contain string label and rationale")
    return record, errors, normalizations


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def save_prompt_without_overwriting(path: Path, content: str) -> None:
    if path.exists():
        if path.read_text(encoding="utf-8") != content:
            die(
                f"refusing to overwrite a different assembled prompt: {path}; "
                "choose another --run-label or --output-dir"
            )
        return
    path.write_text(content, encoding="utf-8")


def revalidate_saved_responses(output_dir: Path) -> None:
    response_paths = sorted(output_dir.glob("*--response.txt"))
    if not response_paths:
        die(f"no saved --response.txt files found in {output_dir}")
    for response_path in response_paths:
        stem = response_path.name.removesuffix("--response.txt")
        metadata_path = output_dir / f"{stem}--metadata.json"
        metadata: dict[str, Any] = {}
        if metadata_path.exists():
            try:
                loaded = json.loads(read(metadata_path))
                if isinstance(loaded, dict):
                    metadata = loaded
            except json.JSONDecodeError:
                pass
        normalized_content, normalizations = normalize_json_response(read(response_path))
        record, errors, record_normalizations = validate_record(normalized_content)
        normalizations.extend(record_normalizations)
        if record is not None:
            # Preserve every parseable object for inspection, even when it
            # fails schema/taxonomy validation. The metadata remains the
            # authority for whether downstream processing may use it.
            write_json(output_dir / f"{stem}--record.json", record)
        status = "valid" if record is not None and not errors else "needs_review"
        metadata.update({
            "status": status,
            "normalizations": normalizations,
            "validation_errors": errors,
            "revalidated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        })
        write_json(metadata_path, metadata)
        detail = f" ({', '.join(normalizations)})" if normalizations else ""
        if status == "valid":
            print(f"valid: {stem}{detail}")
        else:
            print(f"needs_review: {stem}: {'; '.join(errors)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, default=DEFAULT_INPUTS, help="Directory of completed source envelopes")
    parser.add_argument("--input-file", action="append", type=Path, help="Use this source envelope only; repeatable")
    parser.add_argument(
        "--assembled-prompt", action="append", type=Path,
        help="Send this previously assembled prompt unchanged; repeatable. Results default to the prompt's directory",
    )
    parser.add_argument("--output-dir", type=Path, help=f"Directory for raw responses and metadata (default for source envelopes: {DEFAULT_OUTPUTS})")
    parser.add_argument("--prompt-file", type=Path, default=PROMPT_PATH, help="Prompt template to send; supports schema/taxonomy/source markers")
    parser.add_argument("--run-label", help="Stable label inserted into prompt and model-output filenames, such as run-2")
    parser.add_argument("--source-text-format", help="Brief description of the supplied passage layout, saved in result metadata")
    parser.add_argument("--model", action="append", help="OpenRouter model ID; repeat to compare models")
    parser.add_argument("--tier", action="append", metavar="TIER[,TIER...]", help="Add every current Model Labs model in these pricing tier(s); repeatable or comma-separated")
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
    parser.add_argument("--model-catalog", type=Path, default=DEFAULT_MODEL_CATALOG, help="Model Labs generated catalog path (or set MODEL_LABS_CATALOG)")
    parser.add_argument("--list-models", action="store_true", help="List current catalog models, optionally filtered by --tier, and exit")
    parser.add_argument("--temperature", type=float, help="Sampling temperature applied to every selected model")
    parser.add_argument("--thinking-effort", help="OpenRouter reasoning effort (none, low, medium, high, etc.)")
    parser.add_argument("--max-tokens", type=int, help="Maximum model output tokens")
    parser.add_argument("--timeout", type=int, default=300, help="Per-request timeout in seconds")
    parser.add_argument("--concurrency", type=int, default=10, help="Maximum simultaneous model requests (default: 10)")
    parser.add_argument(
        "--resume",
        action="store_true",
        help=(
            "Skip saved valid/needs-review responses and retry request "
            "failures or models without outputs"
        ),
    )
    parser.add_argument("--run", action="store_true", help="Send requests to OpenRouter; otherwise only assemble prompts")
    parser.add_argument("--revalidate", action="store_true", help="Revalidate saved response files without sending OpenRouter requests")
    parser.add_argument("--limit", type=int, help="Process at most this many source-envelope files")
    parser.add_argument("--init-envelope", metavar="PASSAGE_ID", choices=sorted(PILOT_PASSAGES), help="Create an empty local source envelope and exit")
    parser.add_argument("--translation", help="Translation label required with --init-envelope")
    args = parser.parse_args()
    args.tier = parse_tiers(args.tier)
    if args.run_label and safe_slug(args.run_label) != args.run_label:
        die("--run-label may contain only lowercase letters, digits, and hyphens")
    if args.assembled_prompt and args.input_file:
        die("--assembled-prompt cannot be combined with --input-file")
    if args.assembled_prompt and args.run_label:
        die("--run-label cannot be combined with --assembled-prompt; the reviewed prompt filename supplies the label")
    if args.top_models is not None and args.top_models < 1:
        die("--top-models must be positive")
    if args.top_models is not None and not args.model_ranking:
        die("--top-models requires --model-ranking")

    if args.init_envelope:
        if not args.translation:
            die("--translation is required with --init-envelope")
        print(f"created: {initialize_envelope(args.inputs, args.init_envelope, args.translation)}")
        return
    if args.list_models:
        list_catalog_models(args.model_catalog, args.tier)
        return
    if args.revalidate:
        revalidate_saved_responses(args.output_dir or DEFAULT_OUTPUTS)
        return
    catalog_generated_at: str | None = None
    tier_model_ids: list[str] = []
    ranked_model_ids: list[str] = []
    if args.tier:
        catalog_generated_at, tier_model_ids = tier_models(args.model_catalog, args.tier)
    if args.model_ranking:
        ranked_model_ids = load_ranked_models(
            args.model_ranking,
            args.top_models,
        )
    models = list(
        dict.fromkeys(
            (args.model or []) + ranked_model_ids + tier_model_ids
        )
    )
    if not models:
        die(
            "provide at least one --model, --model-ranking, or --tier "
            "unless using --init-envelope or --list-models"
        )

    if args.temperature is not None and not 0 <= args.temperature <= 2:
        die("--temperature must be between 0 and 2")
    if args.limit is not None and args.limit < 1:
        die("--limit must be positive")
    if args.concurrency < 1:
        die("--concurrency must be positive")
    using_assembled_prompts = bool(args.assembled_prompt)
    inputs = args.assembled_prompt or args.input_file or sorted(args.inputs.glob("*.md"))
    if args.limit:
        inputs = inputs[:args.limit]
    if not inputs:
        die(f"no source envelopes supplied or found in {args.inputs}")

    parameter_support = supported_parameter_map(args.model_catalog) if args.temperature is not None else {}

    invocation_cost_entries: list[dict[str, Any]] = []
    for input_path in inputs:
        output_dir = args.output_dir or (input_path.parent if using_assembled_prompts else DEFAULT_OUTPUTS)
        output_dir.mkdir(parents=True, exist_ok=True)
        if using_assembled_prompts:
            envelope, prompt = parse_assembled_prompt(input_path)
            prompt_stem = input_path.name.removesuffix("--prompt.md")
            if prompt_stem == input_path.name:
                prompt_stem = input_path.stem
            prompt_path = output_dir / f"{prompt_stem}--prompt.md"
            if prompt_path.resolve() != input_path.resolve():
                save_prompt_without_overwriting(prompt_path, prompt)
        else:
            envelope = parse_envelope(input_path)
            prompt = build_prompt(envelope, args.prompt_file)
            prompt_stem = f"{safe_slug(envelope['id'])}--{safe_slug(envelope['translation'])}"
            if args.run_label:
                prompt_stem = f"{prompt_stem}--{args.run_label}"
            prompt_path = output_dir / f"{prompt_stem}--prompt.md"
            save_prompt_without_overwriting(prompt_path, prompt)
        prompt_sha256 = sha256_text(prompt)
        if not args.run:
            action = "ready" if using_assembled_prompts else "assembled"
            print(f"{action}: {prompt_path}")
            print(f"models: {len(models)}")
            for model in models:
                print(f"  {model}")
            print("network requests: 0 (pass --run to send)")
            continue

        models_to_run: list[str] = []
        skipped_models: list[str] = []
        for model in models:
            stem = f"{prompt_stem}--{safe_slug(model)}"
            response_path = output_dir / f"{stem}--response.txt"
            raw_path = output_dir / f"{stem}--raw-response.json"
            record_path = output_dir / f"{stem}--record.json"
            metadata_path = output_dir / f"{stem}--metadata.json"
            has_existing_artifact = any(
                path.exists()
                for path in (
                    response_path,
                    raw_path,
                    record_path,
                    metadata_path,
                )
            )
            if not has_existing_artifact:
                models_to_run.append(model)
                continue
            if not args.resume:
                die(
                    f"existing output found for {model}: {stem}; use "
                    "--resume or choose another --run-label/--output-dir"
                )

            metadata = read_metadata(metadata_path)
            existing_prompt_sha256 = metadata.get("prompt_sha256")
            if (
                existing_prompt_sha256
                and existing_prompt_sha256 != prompt_sha256
            ):
                die(
                    f"cannot resume {model}: saved metadata has a different "
                    "prompt SHA-256"
                )
            existing_prompt_file = metadata.get("prompt_file")
            if (
                not existing_prompt_sha256
                and isinstance(existing_prompt_file, str)
                and Path(existing_prompt_file).resolve()
                != prompt_path.resolve()
            ):
                die(
                    f"cannot resume {model}: legacy metadata points to a "
                    "different prompt file"
                )

            status = metadata.get("status")
            if status in TERMINAL_RESPONSE_STATUSES and response_path.exists():
                print(f"skipping_existing: {stem}")
                skipped_models.append(model)
                continue
            if (
                status == "request_error"
                and not response_path.exists()
                and not raw_path.exists()
                and not record_path.exists()
            ):
                models_to_run.append(model)
                continue
            die(
                f"cannot safely resume ambiguous existing output for "
                f"{model}: {stem}"
            )

        def run_model(
            model: str,
        ) -> tuple[str, str, str, str | None, dict[str, Any]]:
            stem = f"{prompt_stem}--{safe_slug(model)}"
            model_temperature, temperature_omitted = temperature_for_model(args.temperature, model, parameter_support)

            started = dt.datetime.now(dt.timezone.utc)
            attempt_count = 0
            print(f"starting: {stem}", file=sys.stderr)
            try:
                while True:
                    attempt_count += 1
                    try:
                        content, usage, raw = call_openrouter_with_deadline(
                            prompt=prompt, model=model, temperature=model_temperature,
                            thinking_effort=args.thinking_effort, max_tokens=args.max_tokens, timeout=args.timeout,
                        )
                        break
                    except RuntimeError as exc:
                        if str(exc) != MISSING_CONTENT_ERROR or attempt_count >= 2:
                            raise
                        print(f"retrying_missing_content: {stem}", file=sys.stderr)
                        time.sleep(1)
                (output_dir / f"{stem}--response.txt").write_text(content, encoding="utf-8")
                write_json(output_dir / f"{stem}--raw-response.json", raw)
                normalized_content, normalizations = normalize_json_response(content)
                record, errors, record_normalizations = validate_record(normalized_content)
                normalizations.extend(record_normalizations)
                if record is not None:
                    # A needs-review response is often structurally useful;
                    # save its parsed record alongside the raw response and
                    # record its validation errors in metadata.
                    write_json(output_dir / f"{stem}--record.json", record)
                metadata = {
                    "status": "valid" if record is not None and not errors else "needs_review",
                    "input": str(input_path), "model": model, "temperature": model_temperature,
                    "requested_temperature": args.temperature,
                    "omitted_unsupported_parameters": ["temperature"] if temperature_omitted else [],
                    "thinking_effort": args.thinking_effort, "max_tokens": args.max_tokens,
                    "model_tiers": args.tier or [], "model_catalog": str(args.model_catalog),
                    "model_catalog_generated_at": catalog_generated_at,
                    "prompt_file": str(prompt_path),
                    "prompt_sha256": prompt_sha256,
                    "prompt_template": None if using_assembled_prompts else str(args.prompt_file),
                    "assembled_prompt_input": using_assembled_prompts,
                    "model_ranking": (
                        str(args.model_ranking) if args.model_ranking else None
                    ),
                    "top_models": args.top_models,
                    "run_label": args.run_label,
                    "source_text_format": args.source_text_format,
                    "attempt_count": attempt_count,
                    "started_at": started.isoformat(), "finished_at": dt.datetime.now(dt.timezone.utc).isoformat(),
                    "usage": usage, "normalizations": normalizations, "validation_errors": errors,
                }
                write_json(output_dir / f"{stem}--metadata.json", metadata)
                if metadata["status"] == "needs_review":
                    return (
                        model,
                        "needs_review",
                        f"needs_review: {stem}: {'; '.join(errors)}",
                        None,
                        usage,
                    )
                suffix = f" ({', '.join(normalizations)})" if normalizations else ""
                return model, "valid", f"valid: {stem}{suffix}", None, usage
            except SystemExit:
                raise
            except Exception as exc:  # Preserve enough context to continue other models/inputs.
                command = rerun_command(args, input_path, model, using_assembled_prompts)
                write_json(output_dir / f"{stem}--metadata.json", {
                    "status": "request_error", "input": str(input_path), "model": model,
                    "temperature": model_temperature,
                    "requested_temperature": args.temperature,
                    "omitted_unsupported_parameters": ["temperature"] if temperature_omitted else [],
                    "thinking_effort": args.thinking_effort,
                    "max_tokens": args.max_tokens,
                    "model_tiers": args.tier or [],
                    "model_catalog": str(args.model_catalog),
                    "model_catalog_generated_at": catalog_generated_at,
                    "prompt_file": str(prompt_path),
                    "prompt_sha256": prompt_sha256,
                    "prompt_template": None if using_assembled_prompts else str(args.prompt_file),
                    "assembled_prompt_input": using_assembled_prompts,
                    "model_ranking": (
                        str(args.model_ranking) if args.model_ranking else None
                    ),
                    "top_models": args.top_models,
                    "run_label": args.run_label,
                    "source_text_format": args.source_text_format,
                    "attempt_count": attempt_count,
                    "started_at": started.isoformat(), "finished_at": dt.datetime.now(dt.timezone.utc).isoformat(),
                    "error": str(exc),
                    "rerun_command": command,
                })
                return (
                    model,
                    "request_error",
                    f"request_error: {stem}: {exc}",
                    command,
                    {},
                )

        prompt_invocation_entries: list[dict[str, Any]] = []
        if models_to_run:
            print(
                f"sending {len(models_to_run)} prompt(s) to OpenRouter with "
                f"concurrency {min(args.concurrency, len(models_to_run))}",
                file=sys.stderr,
            )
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
                    model, status, message, command, usage = future.result()
                    entry = cost_report_entry(model, status, usage)
                    prompt_invocation_entries.append(entry)
                    invocation_cost_entries.append(entry)
                    print(f"{completed}/{len(models_to_run)} {message}")
                    if status == "request_error" and command:
                        print(f"  rerun: {command}")
        else:
            print(f"nothing to run for {prompt_stem}")

        selected_entries: list[dict[str, Any]] = []
        for model in models:
            stem = f"{prompt_stem}--{safe_slug(model)}"
            metadata = read_metadata(
                output_dir / f"{stem}--metadata.json"
            )
            usage = metadata.get("usage")
            selected_entries.append(
                cost_report_entry(
                    model,
                    str(metadata.get("status", "missing")),
                    usage if isinstance(usage, dict) else {},
                )
            )
        cost_report = {
            "schema_version": 1,
            "generated_at": dt.datetime.now(
                dt.timezone.utc
            ).isoformat(),
            "currency": "USD",
            "cost_basis": "OpenRouter response usage.cost",
            "prompt_file": str(prompt_path),
            "current_invocation": cost_report_section(
                prompt_invocation_entries
            ),
            "selected_outputs": cost_report_section(selected_entries),
            "limitations": [
                (
                    "Requests that fail or time out without returning usage "
                    "are not included in reported cost totals."
                ),
                (
                    "If a missing-content response is retried, only attempts "
                    "whose usage reached the runner can be included."
                ),
                (
                    "BYOK provider charges are external to OpenRouter's "
                    "reported cost."
                ),
            ],
        }
        cost_report_path = output_dir / f"{prompt_stem}--cost-report.json"
        write_json(cost_report_path, cost_report)
        print_cost_report(
            cost_report["current_invocation"],
            label=f"this invocation: {prompt_stem}",
        )
        if skipped_models:
            selected_total = cost_report["selected_outputs"]["summary"][
                "total_cost_usd"
            ]
            print(
                "selected outputs total (including skipped existing): "
                f"${selected_total:.8f}"
            )
        print(f"cost report: {cost_report_path}")

    if args.run and len(inputs) > 1:
        print_cost_report(
            cost_report_section(invocation_cost_entries),
            label="combined current invocation",
        )


if __name__ == "__main__":
    main()
