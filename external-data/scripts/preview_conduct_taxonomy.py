#!/usr/bin/env python3
"""Read-only preview of taxonomy/conduct-proposal.json on current ungrouped evidence."""
import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def main():
    proposal = json.loads((ROOT / "taxonomy/conduct-proposal.json").read_text())
    # Written against the pre-v3 data; v3 is live (taxonomy/conduct-taxonomy.md).
    backup = ROOT / "external-data/derived-untracked/gospel-explorer/pre-taxonomy-v3-20261124/data.json"
    data = json.loads((backup if backup.exists() else ROOT / "gospel-explorer/data.json").read_text())
    families = proposal["families"] + proposal["proposed_exits"]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", choices=[f["label"] for f in families],
                        help="Also show each existing teaching label, count and source passage in this proposed family.")
    args = parser.parse_args()
    dim = data["dimensions"]["teachings"]
    groups = {g["id"] for g in dim["groups"] if g["realm"] == "world"}
    evidence = {c["id"]: set() for c in dim["codes"] if c["group"] in groups}
    labels = {c["id"]: c["label"] for c in dim["codes"]}
    for passage in data["passages"]:
        for item in passage["teachings"]:
            code = item["code"]
            if code in evidence:
                if passage["id"] in evidence[code]:
                    raise ValueError(f"Repeated teaching in one passage: {code}, {passage['id']}")
                evidence[code].add(passage["id"])
    used = {code for code, passages in evidence.items() if passages}
    seen = set()

    def leaves(node):
        if "branches" in node:
            if "codes" in node:
                raise ValueError(f"Mixed branch: {node['label']}")
            return [c for b in node["branches"] for c in leaves(b)]
        codes = node["codes"]
        if not codes:
            raise ValueError(f"Empty leaf: {node['label']}")
        for c in codes:
            if c not in used or c in seen:
                raise ValueError(f"Unknown, unused or repeated primary home: {c}")
            seen.add(c)
        return codes

    def row(label, codes):
        passages = set().union(*(evidence[c] for c in codes))
        associations = sum(len(evidence[c]) for c in codes)
        print(f"{label:47} {len(codes):6} {associations:7} {len(passages):9}")

    print(f"{'Proposed home':47} {'Codes':>6} {'Items':>7} {'Passages':>9}")
    conduct = []
    for family in proposal["families"]:
        codes = leaves(family)
        conduct.extend(codes)
        row(family["label"], codes)
        for branch in family.get("branches", []):
            row("  " + branch["label"], branch["codes"])
    row("Proposed conduct subtotal", conduct)
    for exit_group in proposal["proposed_exits"]:
        row(exit_group["label"], leaves(exit_group))
    if seen != used:
        raise ValueError(f"Missing primary homes: {sorted(used - seen)}")
    row("Original conduct inventory (including exits)", sorted(used))
    if args.family:
        family = next(f for f in families if f["label"] == args.family)
        for branch in family.get("branches", [family]):
            print(f"\n{branch['label']} — {branch['rule']}")
            for code in branch["codes"]:
                refs = [p["reference"] for p in data["passages"] if p["id"] in evidence[code]]
                print(f"  {labels[code]} [{len(refs)}]  {'; '.join(refs)}")


if __name__ == "__main__":
    main()
