#!/usr/bin/env python3
"""Validate published primary and secondary reader routes; --markdown prints the current directory."""
import argparse
import json
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def render():
    data = json.loads((ROOT / "gospel-explorer/data.json").read_text())
    dim = data["dimensions"]["teachings"]
    groups = {g["id"]: g for g in dim["groups"]}
    codes = {c["id"]: c for c in dim["codes"]}
    def leaf(g):
        return {**g, "codes": [c for c in codes if codes[c]["group"] == g["id"]]}
    nested = {ch["group"] for f in dim["hierarchy"] for ch in f["children"]}
    families = [{**f, "branches": [leaf(groups[ch["group"]]) for ch in f["children"]]}
                for f in dim["hierarchy"]]
    families.extend(leaf(g) for g in groups.values() if g["realm"] == "world" and g["id"] not in nested)
    plan = {"families": families, "also_find": dim["also_find"]}
    evidence = defaultdict(dict)
    for p in data["passages"]:
        for item in p["teachings"]:
            hits = evidence[item["code"]]
            if p["reference"] in hits:
                raise ValueError(f"Duplicate observation: {item['code']}, {p['reference']}")
            hits[p["reference"]] = item
    conduct = {c for c in evidence if groups[codes[c]["group"]]["realm"] == "world"}
    paths = {g: "God & faith › " + v["label"] for g, v in groups.items() if v["realm"] == "god"}
    homes, members, also = {}, {}, defaultdict(list)
    for f in plan["families"]:
        if f["id"] in paths:
            raise ValueError(f"Repeated family: {f['id']}")
        paths[f["id"]] = f["label"]
        family_codes = []
        for leaf in f.get("branches", [f]):
            if leaf is not f:
                if leaf["id"] in paths:
                    raise ValueError(f"Repeated branch: {leaf['id']}")
                paths[leaf["id"]] = f["label"] + " › " + leaf["label"]
            for c in leaf["codes"]:
                if c in homes or c not in conduct:
                    raise ValueError(f"Duplicate or non-conduct primary home: {c}")
                homes[c] = leaf["id"]
            members[leaf["id"]] = leaf["codes"]
            family_codes.extend(leaf["codes"])
        members[f["id"]] = family_codes
    if set(homes) != conduct:
        raise ValueError(f"Missing primary homes: {sorted(conduct - set(homes))}")
    seen_links = set()
    for link in plan["also_find"]:
        route, c = link["from"], link["code"]
        if route not in paths or c not in homes or c in members.get(route, []) or (route, c) in seen_links:
            raise ValueError(f"Invalid, redundant or repeated alternate route: {link}")
        if "only_in" in link and (not link["only_in"] or set(link["only_in"]) - set(evidence[c])):
            raise ValueError(f"Route references evidence this code does not have: {link}")
        seen_links.add((route, c))
        also[route].append(link)

    def totals(cs):
        return len(cs), sum(len(evidence[c]) for c in cs), len({r for c in cs for r in evidence[c]})

    lines = ["# Where to find each conduct teaching", "",
             "Generated from the live explorer. [Read the release notes](reader-release.md). "
             "A “See also” is a way in, not another teaching or occurrence.", "",
             "| Family | Teachings | Passage–teaching pairs | Distinct passages |",
             "|---|---:|---:|---:|"]
    for f in plan["families"]:
        n, a, p = totals(members[f["id"]])
        lines.append(f"| {f['label']} | {n} | {a} | {p} |")
    n, a, p = totals(homes)
    lines.extend([f"| **All conduct** | **{n}** | **{a}** | **{p}** |", "",
                  "Distinct-passage totals are unions, not sums. No alternate route enters these totals."])

    def crossrefs(r):
        if not also[r]:
            return
        lines.extend(["", "**See also (not counted here):**", ""])
        for link in also[r]:
            c = link["code"]
            limit = " Evidence for this connection: " + "; ".join(link["only_in"]) + "." if "only_in" in link else ""
            lines.append(f"- {codes[c]['label']} → **{paths[homes[c]]}**. {link['why']}{limit}")

    for f in plan["families"]:
        lines.extend(["", "## " + f["label"]])
        for leaf in f.get("branches", [f]):
            if leaf is not f:
                lines.extend(["", "### " + leaf["label"]])
            lines.extend(["", "| Teaching (counted here) | Pairs | Example source passage |", "|---|---:|---|"])
            for c in leaf["codes"]:
                lines.append(f"| {codes[c]['label']} | {len(evidence[c])} | {next(iter(evidence[c]))} |")
            crossrefs(leaf["id"])
        if "branches" in f:
            crossrefs(f["id"])
    lines.extend(["", "## Alternate routes from God & faith"])
    for r in paths:
        if r in groups and groups[r]["realm"] == "god" and also[r]:
            lines.extend(["", "### " + paths[r]])
            crossrefs(r)
    return "\n".join(lines) + "\n", (n, a, p), len(seen_links)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--markdown", action="store_true")
    mode.add_argument("--check", action="store_true", help="also check the saved Markdown preview")
    args = parser.parse_args()
    report, (n, a, p), links = render()
    if args.markdown:
        print(report, end="")
    else:
        if args.check and report != (ROOT / "taxonomy/reader-directory.md").read_text():
            parser.exit(1, "Saved reader directory has drifted from the data or proposal.\n")
        print(f"Verified {n} unique primary homes, {a} pairs, {p} distinct passages, "
              f"{links} uncounted alternate routes.")
