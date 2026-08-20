#!/usr/bin/env python3
"""Named, mechanical validation contracts for OpenRouter responses."""

from __future__ import annotations

import re
from typing import Any


CONTRACT_REQUIRED_SECTIONS = {
    "none": (),
    "topic-analysis": (
        "Scope and method",
        "Reference-evidence synthesis",
        "Reviewed family comparison",
        "Provisional candidate canonical set",
        "Coverage ranking",
        "Non-candidate output and quality caveats",
        "Cluster reconciliation through 0.30",
        "Bottom line",
    ),
    "topic-synthesis": (
        "Authoritative canonical topics",
        "Consolidation note",
    ),
    "topic-form-selection": (
        "Canonical form selections",
        "Selection note",
    ),
}


def normalize_heading(value: str) -> str:
    value = re.sub(r"^\s*\d+\s*[.)-]\s*", "", value)
    value = re.sub(r"[*_`]", "", value)
    value = value.replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", value).strip().casefold()


def required_sections(
    contract: str,
    additional_sections: list[str] | None = None,
) -> tuple[str, ...]:
    """Resolve a named contract plus repeatable caller-supplied headings."""
    return tuple(
        dict.fromkeys(
            (
                *CONTRACT_REQUIRED_SECTIONS[contract],
                *(additional_sections or []),
            )
        )
    )


def validate_response(
    content: str,
    contract: str,
    sections: tuple[str, ...],
) -> dict[str, Any]:
    """Check only the selected contract; do not claim substantive correctness."""
    headings = re.findall(r"(?m)^#{1,6}\s+(.+?)\s*$", content)
    normalized_headings = [normalize_heading(heading) for heading in headings]
    found_sections: list[str] = []
    missing_sections: list[str] = []
    for section in sections:
        expected = normalize_heading(section)
        if any(
            expected == heading or expected in heading
            for heading in normalized_headings
        ):
            found_sections.append(section)
        else:
            missing_sections.append(section)

    errors: list[str] = []
    if not content.strip():
        errors.append("response is empty")
    if missing_sections:
        errors.append(
            "missing required Markdown section(s): "
            + ", ".join(missing_sections)
        )
    return {
        "scope": "nonempty-only" if not sections else "report-contract-only",
        "contract": contract,
        "response_characters": len(content),
        "heading_count": len(headings),
        "required_sections": list(sections),
        "found_sections": found_sections,
        "missing_sections": missing_sections,
        "errors": errors,
    }
