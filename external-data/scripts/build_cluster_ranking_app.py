#!/usr/bin/env python3
"""Build the blind ranker from locally proposed teaching clusters.

This keeps semantic grouping local (embedding + clustering) while retaining the
existing ranking UI's blinded model comparison and aggregate scoring.
"""

from __future__ import annotations

import argparse
import http.server
import json
import re
import shutil
from pathlib import Path
from typing import Any

from ranking_passage_context import DEFAULT_CATALOG, load_passage_context, normalized_reference


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CLUSTERS = ROOT / "external-data" / "derived-untracked" / "luke-pilot" / "luke-12-13-34--TIB--temp-0--teaching-clusters.json"
DEFAULT_RECORDS_DIR = ROOT / "external-data" / "derived-untracked" / "luke-pilot"
DEFAULT_GLOB = "luke-12-13-34--TIB--temp-0--*--record.json"
DEFAULT_REFERENCE = "Luke 12:13-34"
DEFAULT_OUTPUT_DIR = ROOT / "external-data" / "derived-untracked" / "teaching-ranker" / "luke-12-13-34-temp-0"
APP_SOURCE_DIR = ROOT / "external-data" / "ranking-app"


def response_models(
    records_dir: Path, filename_glob: str, reference: str, exclude_filename_globs: list[str], include_needs_review: bool,
) -> dict[str, str]:
    paths: list[tuple[str, Path, dict[str, Any]]] = []
    for path in sorted(records_dir.glob(filename_glob)):
        if any(path.match(pattern) for pattern in exclude_filename_globs):
            continue
        metadata_path = path.with_name(path.name.replace("--record.json", "--metadata.json"))
        if metadata_path.exists():
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            if metadata.get("status") != "valid":
                continue
        record = json.loads(path.read_text(encoding="utf-8"))
        if normalized_reference(record.get("reference", "")) == normalized_reference(reference):
            paths.append((path.name.removesuffix("--record.json"), path, record))
    if include_needs_review:
        metadata_glob = filename_glob.replace("--record.json", "--metadata.json")
        for metadata_path in records_dir.glob(metadata_glob):
            if any(metadata_path.match(pattern.replace("--record.json", "--metadata.json")) for pattern in exclude_filename_globs):
                continue
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            if metadata.get("status") != "needs_review":
                continue
            response_path = metadata_path.with_name(metadata_path.name.replace("--metadata.json", "--response.txt"))
            try:
                content = response_path.read_text(encoding="utf-8")
                match = re.fullmatch(r"\s*```(?:json)?[ \t]*\n?(.*?)\n?```\s*", content, flags=re.IGNORECASE | re.DOTALL)
                record = json.loads(match.group(1) if match else content)
            except (OSError, json.JSONDecodeError):
                continue
            if normalized_reference(record.get("reference", "")) == normalized_reference(reference):
                paths.append((metadata_path.name.removesuffix("--metadata.json"), metadata_path, record))
    if not paths:
        raise ValueError(f"no records matching {filename_glob!r} for {reference!r}")
    models = {}
    for index, (_, path, _) in enumerate(sorted(paths), start=1):
        metadata_path = path if path.name.endswith("--metadata.json") else path.with_name(path.name.replace("--record.json", "--metadata.json"))
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        model = metadata.get("model")
        if not isinstance(model, str):
            raise ValueError(f"{metadata_path}: missing model")
        models[f"response_{index:03d}"] = model
    return models


def ordered_clusters(clusters: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Make adjacent review groups semantically close using a greedy centroid path."""
    if not all(isinstance(cluster.get("centroid_embedding"), list) for cluster in clusters):
        return clusters
    remaining = list(clusters)
    ordered = [max(remaining, key=lambda cluster: (cluster.get("response_support", 0), cluster.get("member_count", 0)))]
    remaining.remove(ordered[0])
    while remaining:
        current = ordered[-1]["centroid_embedding"]
        next_cluster = max(
            remaining,
            key=lambda cluster: sum(left * right for left, right in zip(current, cluster["centroid_embedding"])),
        )
        ordered.append(next_cluster)
        remaining.remove(next_cluster)
    return ordered


def build_data(
    clusters_path: Path, models: dict[str, str], title: str, source_prefix: str, passage: dict[str, str],
) -> dict[str, Any]:
    source = json.loads(clusters_path.read_text(encoding="utf-8"))
    clusters = source.get("clusters")
    if not isinstance(clusters, list):
        raise ValueError(f"{clusters_path}: no clusters array")
    groups = []
    for cluster in ordered_clusters(clusters):
        if not isinstance(cluster, dict) or not isinstance(cluster.get("members"), list):
            raise ValueError(f"{clusters_path}: invalid cluster")
        candidates = []
        for member in cluster["members"]:
            if not isinstance(member, dict) or not isinstance(member.get("text"), str):
                raise ValueError(f"{clusters_path}: invalid cluster member")
            response_ids = member.get("response_ids")
            if not isinstance(response_ids, list) or not all(response_id in models for response_id in response_ids):
                raise ValueError(f"{clusters_path}: member has unknown response IDs")
            candidates.append({"text": member["text"], "models": sorted(models[response_id] for response_id in response_ids)})
        groups.append({
            "id": cluster["cluster_id"],
            "title": cluster["members"][0]["text"],
            "description": "Local embedding cluster. Nearby groups are ordered by semantic similarity; review whether its label variants express one teaching.",
            "candidates": candidates,
        })
    return {
        "title": title,
        "source_prefix": source_prefix,
        "passage": passage,
        "models": sorted(models.values()),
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
    }


def write_app(output_dir: Path, data: dict[str, Any]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for filename in ("index.html", "app.js", "styles.css"):
        shutil.copy2(APP_SOURCE_DIR / filename, output_dir / filename)
    (output_dir / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def serve(directory: Path, port: int) -> None:
    handler = lambda *args, **kwargs: http.server.SimpleHTTPRequestHandler(*args, directory=str(directory), **kwargs)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    print(f"Serving {directory} at http://127.0.0.1:{port}")
    server.serve_forever()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clusters", type=Path, default=DEFAULT_CLUSTERS)
    parser.add_argument("--records-dir", type=Path, default=DEFAULT_RECORDS_DIR)
    parser.add_argument("--filename-glob", default=DEFAULT_GLOB)
    parser.add_argument("--exclude-filename-glob", action="append", default=[], help="Record filename pattern to exclude; repeatable")
    parser.add_argument("--include-needs-review", action="store_true", help="Include parseable needs-review responses in the blinded comparison")
    parser.add_argument("--reference", default=DEFAULT_REFERENCE)
    parser.add_argument("--translation", default="TIB")
    parser.add_argument("--source-envelope", type=Path, help="Override the source envelope selected by reference and translation")
    parser.add_argument("--passage-context-catalog", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--title", default="Blind teaching-response ranking — Luke 12:13-34, temp 0")
    parser.add_argument("--source-prefix", default="luke-12-13-34-temp-0-local-clusters")
    parser.add_argument("--serve", action="store_true")
    parser.add_argument("--port", type=int, default=8788)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    data = build_data(
        args.clusters,
        response_models(args.records_dir, args.filename_glob, args.reference, args.exclude_filename_glob, args.include_needs_review),
        args.title,
        args.source_prefix,
        load_passage_context(args.reference, args.translation, args.source_envelope, args.passage_context_catalog),
    )
    write_app(args.output_dir, data)
    print(f"Built {len(data['groups'])} cluster groups from {len(data['models'])} model responses: {args.output_dir / 'index.html'}")
    if args.serve:
        serve(args.output_dir, args.port)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        raise SystemExit(f"error: {exc}")
