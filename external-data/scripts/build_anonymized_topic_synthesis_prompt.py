#!/usr/bin/env python3
"""Build an anonymized canonical-topic synthesis prompt from ranked sets."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def read_object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def letter_label(index: int) -> str:
    result = ""
    value = index + 1
    while value:
        value, remainder = divmod(value - 1, 26)
        result = chr(65 + remainder) + result
    return result


def render(source: dict[str, Any], top_count: int) -> str:
    scores = source.get("model_scores")
    if not isinstance(scores, list) or len(scores) < top_count:
        raise ValueError(
            f"score file contains fewer than {top_count} model scores"
        )
    reference = source.get("reference", "the selected passage")
    selected = list(reversed(scores[:top_count]))
    lines = [
        f"# Candidate topics for {reference}",
        "",
        (
            f"Below are {top_count} anonymized model guesses for topics "
            f"mentioned or expressed in {reference}. Each model proposed its "
            "own candidate canonical set."
        ),
    ]
    for index, score in enumerate(selected):
        topics = score.get("candidate_topics")
        if not isinstance(topics, list) or not all(
            isinstance(topic, str) for topic in topics
        ):
            raise ValueError("every selected score must contain topic strings")
        lines += [
            "",
            f"## Model {letter_label(index)} — Topics",
            "",
        ]
        lines.extend(
            f"{number}. {topic}"
            for number, topic in enumerate(topics, start=1)
        )

    lines += [
        "",
        "## Synthesis prompt",
        "",
        (
            f"Compile a final authoritative canonical set of topics for "
            f"{reference} from the candidate lists above."
        ),
        (
            "This task requires deciding both which proposed topics deserve "
            "to make the final set and what the best canonical wording is for "
            "topics expressed in similar forms."
        ),
        "",
        "Apply these rules:",
        "",
        (
            "1. Treat the lists as fallible proposals, not votes or "
            "independent proof that a topic belongs."
        ),
        (
            "2. Merge genuine paraphrases, spelling variants, and labels for "
            "the same semantic topic."
        ),
        (
            "3. Keep meaningfully distinct concepts separate. Do not merge "
            "topics merely because they occur together, share a participant, "
            "recipient, object, or source-text scenario."
        ),
        (
            "4. Split a compound candidate when it contains multiple distinct "
            "topics, and do not let a compound label count as evidence that "
            "those topics should be merged."
        ),
        (
            "5. Balance concision with passage specificity. Prefer short, "
            "self-contained names, but do not shorten them until their "
            "distinctive meaning in this passage is lost."
        ),
        (
            "6. Disfavor overly broad labels such as `Pride`, `Love`, "
            "`Ethics`, or `Conduct` when a more passage-specific topic is "
            "supported."
        ),
        (
            "   Do not manufacture specificity that the evidence does not "
            "support."
        ),
        (
            "7. Exclude labels that are only participants, objects, settings, "
            "applications, broad classificatory frames, or unsupported "
            "inferences unless they are genuinely necessary topics."
        ),
        (
            "8. Do not preserve a topic solely because many models proposed "
            "it, and do not reject a topic solely because few models did."
        ),
        "",
        "Use exactly this Markdown structure:",
        "",
        "## Authoritative canonical topics",
        "",
        (
            "1. A numbered authoritative canonical topic list, with one short "
            "sentence explaining each inclusion."
        ),
        "",
        "## Consolidation note",
        "",
        (
            "A concise note naming the most consequential "
            "merges, splits, and exclusions."
        ),
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scores", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--top", type=int, default=10)
    args = parser.parse_args()
    if args.top < 1:
        parser.error("--top must be positive")

    source = read_object(args.scores)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        render(source, args.top),
        encoding="utf-8",
    )
    print(f"wrote anonymized top-{args.top} prompt to {args.output}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        raise SystemExit(f"error: {exc}")
