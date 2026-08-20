#!/usr/bin/env python3
"""Build a local blind-ranking web app from one OpenRouter comparison run.

The generated app is local-only. It hides model identities while candidates are
ranked, then reveals model-level aggregate scores after every group is ranked
and rated.
"""

from __future__ import annotations

import argparse
import http.server
import json
import re
import shutil
from pathlib import Path

from ranking_passage_context import DEFAULT_CATALOG, load_passage_context


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RESPONSES_DIR = ROOT / "external-data" / "derived-untracked" / "openrouter-runs"
DEFAULT_PREFIX = "luke-10-25-37-authoritative-teachings-run2"
DEFAULT_OUTPUT_DIR = ROOT / "external-data" / "derived-untracked" / "teaching-ranker"
DEFAULT_REFERENCE = "Luke 10:25-37"
APP_SOURCE_DIR = ROOT / "external-data" / "ranking-app"


def group(group_id: str, title: str, description: str, *patterns: str) -> dict[str, object]:
    return {"id": group_id, "title": title, "description": description, "patterns": patterns}


# The groups are intentionally semantic and passage-agnostic in their wording.
# A candidate is displayed once per model per group, using the first matching
# teaching from that model's numbered list.
GROUPS = (
    group("love-god", "Love God completely", "Wholehearted love or devotion to God.", r"\blove god\b"),
    group("love-neighbor", "Love your neighbor", "Love for other people, including the self-comparison when supplied.", r"\blove (?:your )?neighbor", r"\blove neighbors?\b", r"love everyone as yourself"),
    group("compassion-defines-neighbor", "Compassion defines neighborliness", "Compassion or mercy as the defining quality of a neighbor.", r"(?:compassion|mercy).*defines (?:true |your )?neighbor"),
    group("outsiders-are-neighbors", "Social outsiders are neighbors", "The scope of neighborly concern reaches across social boundaries.", r"neighbor(?:s|liness)? includes", r"neighbors? include", r"love includes outsiders", r"(?:love|compassion|mercy|righteousness) transcends social boundaries", r"love transcends boundaries", r"treat social outsiders"),
    group("active-compassion", "Practice active compassion", "Compassion expressed through practical action.", r"show (?:active |practical )?compassion", r"show compassionate action", r"compassion (?:requires|demands) (?:practical )?action", r"practice active compassion", r"practical care is essential", r"discipleship requires active mercy", r"do the merciful thing", r"practical mercy matters most", r"actions prove neighborly love", r"practice mercy daily"),
    group("aid-those-in-need", "Help people in need", "Direct aid to people who are wounded, afflicted, or needy.", r"help (?:those|the) ", r"help the wounded", r"help the afflicted", r"show compassion to the needy", r"neighbor includes anyone in need"),
    group("faith-needs-action", "Faith requires action", "Faith, righteousness, or obedience demonstrated by action rather than words alone.", r"faith requires", r"faith.*action", r"action.*faith", r"action matters more than talk", r"righteousness is shown through action", r"obey through deeds"),
    group("outsiders-model-righteousness", "Outsiders can model righteousness", "A socially marginalized or outsider figure can exemplify righteousness.", r"outsid(?:er|ier)s? (?:can )?(?:model|be|can be|demonstrate|exemplify)", r"outcasts exhibit", r"marginalized figures model"),
    group("ethics-over-ritual", "Ethics outweigh ritual", "Mercy or ethical duty takes priority over ritual observance.", r"ritual", r"ethics outweigh"),
    group("status-not-morality", "Status does not determine morality", "Social or religious status is not a reliable measure of moral worth.", r"\bstatus\b", r"moral worth", r"morality", r"action proves righteousness"),
    group("obedient-love-leads-life", "Obedient love leads to life", "Love and obedience connected to life or eternal life.", r"obedien", r"obey.*life", r"eternal life comes from", r"eternal life requires", r"(?:eternal life.*love|love.*eternal life)"),
    group("love-fulfills-law", "Love fulfills the law", "Love as fulfillment of the law or legal requirements.", r"love fulfills", r"legal requirements"),
    group("imitate-mercy", "Imitate compassionate conduct", "Following a compassionate example or putting learned teaching into practice.", r"imitate", r"emulate", r"practice what you learn"),
    group("reject-self-justification", "Reject self-justification", "A warning against self-justifying motives.", r"self-just"),
)


def parse_teachings(path: Path) -> list[str]:
    numbered_lines = re.findall(r"(?m)^\s*\d+[.)]\s*(.+?)\s*$", path.read_text(encoding="utf-8"))
    return [re.sub(r"\s+", " ", line).strip(" -*_` ") for line in numbered_lines if line.strip()]


def model_for_response(path: Path) -> str:
    metadata_path = path.with_name(path.name.replace("--response.txt", "--metadata.json"))
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    model = metadata.get("model")
    if not isinstance(model, str):
        raise ValueError(f"{metadata_path}: missing model")
    return model


def matches(text: str, definition: dict[str, object]) -> bool:
    return any(re.search(pattern, text, flags=re.IGNORECASE) for pattern in definition["patterns"])


def bundle_key(text: str, group_id: str) -> str:
    """Return a conservative key for wording a reviewer need not compare."""
    normalized = re.sub(r"[^a-z0-9 ]+", "", text.lower())
    normalized = re.sub(r"\s+", " ", normalized).strip()
    # In this group, "fully" and "wholly" are a non-substantive wording
    # variation. Preserve other word-choice differences for human ranking.
    if group_id == "love-god":
        normalized = re.sub(r"\bwholly\b", "fully", normalized)
    return normalized


def bundled_candidates(candidates: list[dict[str, str]], group_id: str) -> list[dict[str, object]]:
    bundles: dict[str, list[dict[str, str]]] = {}
    for candidate in candidates:
        bundles.setdefault(bundle_key(candidate["text"], group_id), []).append(candidate)

    output = []
    for bundle in bundles.values():
        text_counts: dict[str, int] = {}
        for candidate in bundle:
            text_counts[candidate["text"]] = text_counts.get(candidate["text"], 0) + 1
        display_text = sorted(text_counts, key=lambda text: (-text_counts[text], text.casefold()))[0]
        output.append({"text": display_text, "models": sorted(candidate["model"] for candidate in bundle)})
    return sorted(output, key=lambda candidate: (candidate["text"].casefold(), candidate["text"]))


def build_data(responses_dir: Path, prefix: str, passage: dict[str, str]) -> tuple[dict[str, object], list[str]]:
    paths = sorted(responses_dir.glob(f"{prefix}--*--response.txt"))
    if not paths:
        raise FileNotFoundError(f"No response files found for prefix {prefix!r} in {responses_dir}")

    responses = []
    for path in paths:
        responses.append({"model": model_for_response(path), "teachings": parse_teachings(path)})

    groups = []
    matched = {(response["model"], teaching): False for response in responses for teaching in response["teachings"]}
    for definition in GROUPS:
        candidates = []
        for response in responses:
            found = [teaching for teaching in response["teachings"] if matches(teaching, definition)]
            if found:
                for teaching in found:
                    matched[(response["model"], teaching)] = True
                candidates.append({"model": response["model"], "text": found[0]})
        if len(candidates) > 1:
            groups.append({
                "id": definition["id"],
                "title": definition["title"],
                "description": definition["description"],
                "candidates": bundled_candidates(candidates, str(definition["id"])),
            })

    unmatched = [f"{model}: {teaching}" for (model, teaching), was_matched in matched.items() if not was_matched]
    return {
        "title": "Blind teaching-response ranking",
        "source_prefix": prefix,
        "passage": passage,
        "models": sorted(response["model"] for response in responses),
        "groups": groups,
        "rating_scale": [
            {"id": "mandatory", "label": "Mandatory", "weight": 5},
            {"id": "very_good", "label": "Very good", "weight": 4},
            {"id": "good", "label": "Good", "weight": 3},
            {"id": "fair", "label": "Fair", "weight": 1},
            {"id": "questionable", "label": "Questionable", "weight": 0.5},
            {"id": "reject", "label": "Reject", "weight": -1},
            {"id": "invalid", "label": "Entire teaching invalid", "penalty": 50},
        ],
    }, unmatched


def write_app(output_dir: Path, data: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for filename in ("index.html", "app.js", "styles.css"):
        source = APP_SOURCE_DIR / filename
        if not source.exists():
            raise FileNotFoundError(f"Missing app source file: {source}")
        shutil.copy2(source, output_dir / filename)
    (output_dir / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def serve(directory: Path, port: int) -> None:
    handler = lambda *args, **kwargs: http.server.SimpleHTTPRequestHandler(*args, directory=str(directory), **kwargs)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    print(f"Serving {directory} at http://127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--responses-dir", type=Path, default=DEFAULT_RESPONSES_DIR)
    parser.add_argument("--prefix", default=DEFAULT_PREFIX)
    parser.add_argument("--reference", default=DEFAULT_REFERENCE)
    parser.add_argument("--translation", default="TIB")
    parser.add_argument("--source-envelope", type=Path, help="Override the source envelope selected by reference and translation")
    parser.add_argument("--passage-context-catalog", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--serve", action="store_true", help="Serve the generated app locally after building it")
    parser.add_argument("--port", type=int, default=8787)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")

    data, unmatched = build_data(
        args.responses_dir,
        args.prefix,
        load_passage_context(args.reference, args.translation, args.source_envelope, args.passage_context_catalog),
    )
    write_app(args.output_dir, data)
    print(f"Built {len(data['groups'])} teaching groups from {len(data['models'])} model responses: {args.output_dir / 'index.html'}")
    if unmatched:
        print("Unmatched teachings (not included in a comparison group):")
        for item in unmatched:
            print(f"- {item}")
    if args.serve:
        serve(args.output_dir, args.port)


if __name__ == "__main__":
    main()
