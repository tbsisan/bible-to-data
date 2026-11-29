#!/usr/bin/env python3
"""Read, validate and publish the hand-coded Gospel dataset (v2).

The coding lives in gospel-coding/: a codebook plus line-oriented passage
files. No model or network call happens here; this script only parses,
checks and compiles.

  gospel_coding.py show Matthew 5 7      print source text for coding
  gospel_coding.py check                 validate everything coded so far
  gospel_coding.py stats                 code usage report
  gospel_coding.py parallels             compare coding across parallel accounts
  gospel_coding.py build                 validate complete coverage and publish data.json
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CODING = ROOT / "gospel-coding"
SOURCE = ROOT / "external-data/derived-untracked/gospel-explorer/source.json"
V1 = ROOT / "external-data/derived-untracked/gospel-explorer/v1-release/data.json"
OUT = ROOT / "gospel-explorer/data.json"
BOOKS = ["Matthew", "Mark", "Luke", "John"]
MODES = {"d": "direct", "p": "parable", "n": "narrative"}
DIMS = {"T": "teachings", "V": "virtues", "P": "topics", "H": "themes"}


class CodingError(Exception):
    pass


def split(line):
    return [part.strip() for part in line.split("|")]


def parse_section(header):
    """'[T world love] Label | desc' -> dict"""
    match = re.match(r"\[(\w)(?:\s+([^\]\s]+))?(?:\s+([^\]\s]+))?\]\s*(.*)", header)
    if not match:
        raise CodingError(f"Bad section header: {header}")
    dim, a, b, rest = match.groups()
    if dim not in DIMS or (dim == 'T' and (not a or not b)) or (dim in ('V', 'P') and not a):
        raise CodingError(f"Invalid section: {header}")
    label, _, desc = rest.partition("|")
    section = {"dim": dim, "label": label.strip(), "description": desc.strip()}
    if dim == "T":
        realm, _, kind = a.partition("/")
        section.update(id=b, realm=realm, kind=kind or "conduct")
        if (realm, section['kind']) not in {('world', 'conduct'), ('god', 'doctrine'), ('god', 'devotion')}:
            raise CodingError(f"Invalid teaching realm/kind: {header}")
    elif dim == "V":
        polarity, _, sphere = a.partition("/")
        section.update(id=f"{polarity}-{sphere}", polarity=polarity, sphere=sphere)
        if polarity not in ('virtue', 'vice') or sphere not in ('world', 'god'):
            raise CodingError(f"Invalid virtue/vice section: {header}")
    elif dim == "P":
        section.update(id=a)
    else:
        section.update(id="themes")
    return section


class Codebook:
    def __init__(self):
        self.groups = {d: {} for d in DIMS}   # dim -> id -> group
        self.codes = {d: {} for d in DIMS}    # dim -> id -> code

    def add_group(self, section):
        self.groups[section["dim"]].setdefault(section["id"], section)

    def add_code(self, dim, group, cid, label, description="", where=""):
        if group not in self.groups[dim]:
            raise CodingError(f"{where}: unknown {dim} group '{group}'")
        if cid in self.codes[dim]:
            raise CodingError(f"{where}: duplicate {dim} code '{cid}'")
        if not re.fullmatch(r"[a-z0-9-]+", cid) or not label:
            raise CodingError(f"{where}: bad code definition '{cid}'")
        self.codes[dim][cid] = {"id": cid, "label": label, "description": description, "group": group}

    def load(self, path):
        section = None
        for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("["):
                section = parse_section(line)
                self.add_group(section)
                continue
            parts = split(line) + [""]
            if section is None or len(parts) > 4:
                raise CodingError(f"codebook:{n}: expected code | label | optional description under a section")
            self.add_code(section["dim"], section["id"], parts[0], parts[1], parts[2], f"codebook:{n}")

    def inline(self, line, where):
        """+T family | id | label | desc ; +V virtue/world | id | label | desc ; +P group | id | label ; +H id | label | desc"""
        dim = line[1]
        parts = split(line[2:]) + ["", ""]
        if dim == "H":
            self.add_code("H", "themes", parts[0], parts[1], parts[2], where)
        elif dim == "V":
            self.add_code("V", parts[0].replace("/", "-"), parts[1], parts[2], parts[3], where)
        elif dim in ("T", "P"):
            self.add_code(dim, parts[0], parts[1], parts[2], parts[3], where)
        else:
            raise CodingError(f"{where}: bad inline definition")


def load_source():
    return json.loads(SOURCE.read_text(encoding="utf-8"))


def parse_refs(text, verses, where):
    """Expand '21-22,25' or '9:35-38,10:1' into verse ids inside the passage."""
    index = {v["id"]: i for i, v in enumerate(verses)}
    chapters = {v["chapter"] for v in verses}
    multi = len(chapters) > 1
    chapter = None if multi else verses[0]["chapter"]
    result = []

    def point(token):
        nonlocal chapter
        if ":" in token:
            c, v = token.split(":")
            chapter = int(c)
        else:
            v = token
            if chapter is None:
                raise CodingError(f"{where}: passage spans chapters; write chapter:verse in '{text}'")
        vid = f"{chapter}:{int(v)}"
        if vid not in index:
            raise CodingError(f"{where}: verse {vid} is outside the passage")
        return index[vid]

    for part in text.replace(" ", "").split(","):
        if not part:
            continue
        if not re.fullmatch(r"(\d+:)?\d+(-(\d+:)?\d+)?", part):
            raise CodingError(f"{where}: bad verse reference '{part}'")
        if "-" in part:
            a, b = part.split("-")
            i, j = point(a), point(b)
            if j < i:
                raise CodingError(f"{where}: reversed range '{part}'")
            result.extend(range(i, j + 1))
        else:
            result.append(point(part))
    if not result:
        raise CodingError(f"{where}: no verse evidence")
    return [verses[i]["id"] for i in sorted(set(result))]


def parse_range(text, book_verses, where):
    match = re.fullmatch(r"(\d+):(\d+)-(?:(\d+):)?(\d+)", text.replace(" ", "")) or \
        re.fullmatch(r"(\d+):(\d+)()()", text.replace(" ", ""))
    if not match:
        raise CodingError(f"{where}: bad passage range '{text}'")
    c1, v1, c2, v2 = match.groups()
    start = f"{int(c1)}:{int(v1)}"
    end = f"{int(c2 or c1)}:{int(v2 or v1)}"
    ids = [v["id"] for v in book_verses]
    if start not in ids or end not in ids:
        raise CodingError(f"{where}: range {text} not in source")
    i, j = ids.index(start), ids.index(end)
    if j < i:
        raise CodingError(f"{where}: reversed range {text}")
    return i, j


def load_coding(require_complete=False):
    source = load_source()
    book_of = {b.lower(): b for b in BOOKS}
    codebook = Codebook()
    codebook.load(CODING / "codebook.txt")
    passages, warnings = [], []
    position = {b: 0 for b in BOOKS}
    files = sorted((CODING / "passages").glob("*.txt"),
                   key=lambda p: (BOOKS.index(book_of[p.stem.split("-")[0]]), p.stem))
    for path in files:
        book = book_of[path.stem.split("-")[0]]
        verses = source["books"][book]
        current = None
        for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = raw.strip()
            where = f"{path.name}:{n}"
            if not line or line.startswith("#"):
                continue
            if line.startswith("+"):
                codebook.inline(line, where)
                continue
            if line.startswith("@"):
                parts = split(line[1:])
                if len(parts) < 2 or not parts[1]:
                    raise CodingError(f"{where}: passage needs 'range | title'")
                i, j = parse_range(parts[0], verses, where)
                if i != position[book]:
                    expect = verses[position[book]]["id"] if position[book] < len(verses) else "end"
                    raise CodingError(f"{where}: passage starts at {verses[i]['id']} but next uncoded verse is {expect}")
                position[book] = j + 1
                parallel = ""
                for extra in parts[2:]:
                    if extra.startswith("="):
                        parallel = extra[1:].strip()
                    elif extra:
                        raise CodingError(f"{where}: unexpected header field '{extra}'")
                pv = verses[i:j + 1]
                same = pv[0]["chapter"] == pv[-1]["chapter"]
                ref = f"{book} {pv[0]['id']}" if i == j else (
                    f"{book} {pv[0]['id']}–{pv[-1]['verse']}" if same else f"{book} {pv[0]['id']}–{pv[-1]['id']}")
                current = {"id": f"{book.lower()}-{sum(1 for p in passages if p['book'] == book) + 1:03d}",
                           "book": book, "reference": ref, "title": parts[1], "start": pv[0]["id"],
                           "end": pv[-1]["id"], "parallel": parallel, "verses": pv,
                           "teachings": [], "virtues": [], "topics": [], "themes": [], "_where": where,
                           "coding": {"file": f"gospel-coding/passages/{path.name}", "line": n,
                                      "coder": "Claude Fable 5.2 (handoff attribution); source-checked by Codex" if path.name == "matthew-01.txt" else "Codex assistant; direct source coding"}}
                passages.append(current)
                continue
            if current is None:
                raise CodingError(f"{where}: coding line before any passage header")
            tag, _, rest = line.partition(" ")
            if tag in ("T", "V"):
                parts = split(rest)
                if not (len(parts) == 4 or (tag == 'V' and len(parts) == 3)):
                    raise CodingError(f"{where}: expected 'code | mode | verses | text'")
                parts += [""]
                code, mode, refs, text = parts[0], parts[1], parts[2], parts[3]
                if mode not in MODES:
                    raise CodingError(f"{where}: mode must be d, p or n")
                if tag == "T" and not text:
                    raise CodingError(f"{where}: teaching needs a passage statement")
                current[DIMS[tag]].append({"code": code, "mode": MODES[mode],
                                           "evidence": parse_refs(refs, current["verses"], where),
                                           "text": text, "_where": where})
            elif tag in ("P", "H"):
                for item in rest.split(";"):
                    item = item.strip()
                    if not item:
                        continue
                    code, _, refs = item.partition(" ")
                    evidence = parse_refs(refs, current["verses"], where) if refs.strip() else \
                        [v["id"] for v in current["verses"]]
                    current[DIMS[tag]].append({"code": code, "evidence": evidence, "_where": where})
            else:
                raise CodingError(f"{where}: unknown line type '{tag}'")
    # Reference checks run after every file is read so inline definitions can appear anywhere.
    for p in passages:
        for tag, dim in DIMS.items():
            seen = set()
            for item in p[dim]:
                if item["code"] not in codebook.codes[tag]:
                    raise CodingError(f"{item['_where']}: unknown {dim} code '{item['code']}'")
                if item["code"] in seen and tag in ("P", "H"):
                    raise CodingError(f"{item['_where']}: {dim} code '{item['code']}' repeated in passage")
                seen.add(item["code"])
        if not p["topics"]:
            raise CodingError(f"{p['_where']}: {p['reference']} has no topics")
    for book in BOOKS:
        total = len(source["books"][book])
        if position[book] != total:
            message = f"{book}: coded {position[book]} of {total} verse positions"
            if require_complete:
                raise CodingError(message)
            warnings.append(message)
    return source, codebook, passages, warnings


def usage(codebook, passages):
    counts = {d: Counter() for d in DIMS}
    for p in passages:
        for tag, dim in DIMS.items():
            for code in {i["code"] for i in p[dim]}:
                counts[tag][code] += 1
    return counts


def cmd_show(args):
    source = load_source()
    book = next(b for b in BOOKS if b.lower().startswith(args[0].lower()))
    first, last = int(args[1]), int(args[2] if len(args) > 2 else args[1])
    hints = {}
    if V1.exists():
        for p in json.loads(V1.read_text())["passages"]:
            if p["book"] == book:
                hints[p["start"]] = p["title"]
    chapter = None
    for v in source["books"][book]:
        if not first <= v["chapter"] <= last:
            continue
        if v["chapter"] != chapter:
            chapter = v["chapter"]
            print(f"\n=== {book} {chapter} ===")
        if v["id"] in hints:
            print(f"  ~ v1: {hints[v['id']]}")
        note = f"  [note: {' / '.join(v['notes'])}]" if v["notes"] and not v["text"] else ""
        print(f"{v['verse']} {v['text']}{note}")
    if "--keys" in args:
        _, _, passages, _ = load_coding()
        print("\nParallel keys so far:")
        seen = {}
        for p in passages:
            if p["parallel"]:
                seen.setdefault(p["parallel"], []).append(p["reference"])
        for key, refs in seen.items():
            print(f"  ={key}  ({'; '.join(refs)})")


def cmd_check(args):
    source, codebook, passages, warnings = load_coding()
    load_teaching_hierarchy(codebook)
    for w in warnings:
        print("WARN", w)
    by_book = Counter(p["book"] for p in passages)
    items = {dim: sum(len(p[dim]) for p in passages) for dim in DIMS.values()}
    print(f"OK: {len(passages)} passages {dict(by_book)}; items {items}")


def cmd_stats(args):
    source, codebook, passages, warnings = load_coding()
    counts = usage(codebook, passages)
    for tag, dim in DIMS.items():
        if args and args[0] != tag:
            continue
        print(f"\n## {dim}: {len(codebook.codes[tag])} codes, {sum(1 for c in codebook.codes[tag] if counts[tag][c])} used")
        by_group = defaultdict(list)
        for cid, code in codebook.codes[tag].items():
            by_group[code["group"]].append((counts[tag][cid], cid))
        for gid, group in codebook.groups[tag].items():
            rows = sorted(by_group[gid], reverse=True)
            print(f"[{gid}] {group['label']}  total {sum(n for n, _ in rows)}")
            print("   " + ", ".join(f"{cid} {n}" for n, cid in rows))


def cmd_parallels(args):
    source, codebook, passages, warnings = load_coding()
    groups = defaultdict(list)
    for p in passages:
        if p["parallel"]:
            groups[p["parallel"]].append(p)
    for key, members in groups.items():
        if len(members) < 2:
            if "--single" in args:
                print(f"SINGLE ={key}: {members[0]['reference']}")
            continue
        for tag in ("T", "V"):
            sets = [({i["code"] for i in p[DIMS[tag]]}, p) for p in members]
            common = set.intersection(*(s for s, _ in sets))
            if all(s == common for s, _ in sets):
                continue
            print(f"\n={key} [{tag}] common: {', '.join(sorted(common)) or '-'}")
            for s, p in sets:
                print(f"   {p['reference']}: +{', '.join(sorted(s - common)) or '-'}")


def load_teaching_hierarchy(codebook, config=None):
    """Validate optional display depth without changing the codebook assignments."""
    if config is None:
        path = CODING / 'teaching-hierarchy.json'
        if not path.exists():
            return []
        config = json.loads(path.read_text(encoding='utf-8'))
    if config.get('version') != 1 or not isinstance(config.get('nodes'), list):
        raise CodingError('teaching-hierarchy.json: expected version 1 and a nodes list')
    ids, claimed = set(), set()

    def visit(node):
        if not isinstance(node, dict) or not re.fullmatch(r'[a-z0-9-]+', node.get('id', '')) or not node.get('label'):
            raise CodingError('teaching-hierarchy.json: every node needs an id and label')
        if node['id'] in ids:
            raise CodingError(f"teaching-hierarchy.json: duplicate node {node['id']}")
        ids.add(node['id'])
        if ('group' in node) == ('children' in node):
            raise CodingError(f"teaching-hierarchy.json: {node['id']} needs either group or children")
        if 'group' in node:
            gid = node['group']
            if gid not in codebook.groups['T'] or gid in claimed:
                raise CodingError(f'teaching-hierarchy.json: unknown or repeated group {gid}')
            claimed.add(gid)
            group = codebook.groups['T'][gid]
            return {(group['realm'], group['kind'])}
        if not isinstance(node['children'], list) or not node['children']:
            raise CodingError(f"teaching-hierarchy.json: empty children for {node['id']}")
        categories = set().union(*(visit(c) for c in node['children']))
        if len(categories) != 1:
            raise CodingError(f"teaching-hierarchy.json: {node['id']} must preserve realm/kind boundaries")
        return categories

    for node in config['nodes']:
        visit(node)
    collisions = ids & (set(codebook.groups['T']) - claimed)
    if collisions:
        raise CodingError(f'teaching-hierarchy.json: node ids collide with unlisted groups: {collisions}')
    return config['nodes']


def reader_navigation(vocabulary, passages):
    """Return only validated, zero-weight pointers and passage-specific reading notes."""
    config = json.loads((CODING / 'teaching-hierarchy.json').read_text())
    notes = json.loads((CODING / 'taxonomy-reader-2026-11-26.json').read_text())['evidence_contexts']
    codes = {c['id']: c['group'] for c in vocabulary['codes']}
    descendants = {g['id']: {g['id']} for g in vocabulary['groups']}

    def index(n):
        groups = {n['group']} if 'group' in n else set().union(*(index(c) for c in n['children']))
        descendants[n['id']] = groups
        return groups

    for node in vocabulary['hierarchy']:
        index(node)
    hits = {c: set() for c in codes}
    for p in passages:
        for item in p['teachings']:
            hits[item['code']].add(p['reference'])
    seen = set()
    for link in config['also_find']:
        route, cid = link['from'], link['code']
        refs = link.get('only_in')
        if (route not in descendants or cid not in codes or codes[cid] in descendants[route]
                or (route, cid) in seen or not link['why'].strip()
                or (refs is not None and (not refs or not set(refs) <= hits[cid]))):
            raise CodingError(f'Invalid See also route: {link}')
        seen.add((route, cid))
    for cid, buckets in notes.items():
        refs = [ref for entries in buckets.values() for ref in entries]
        if cid not in hits or len(refs) != len(set(refs)) or set(refs) - hits[cid]:
            raise CodingError(f'Invalid reading notes for {cid}')
    return {'also_find': config['also_find'], 'evidence_contexts': notes}


def cmd_build(args):
    source, codebook, passages, warnings = load_coding(require_complete=True)
    counts = usage(codebook, passages)
    for w in warnings:
        print("WARN", w)
    dimensions = {}
    for tag, dim in DIMS.items():
        used_groups = {codebook.codes[tag][c]["group"] for c in codebook.codes[tag] if counts[tag][c]}
        groups = [{k: v for k, v in g.items() if k != "dim"} for gid, g in codebook.groups[tag].items()
                  if gid in used_groups]
        codes = [c for cid, c in codebook.codes[tag].items() if counts[tag][cid]]
        dimensions[dim] = {"groups": groups, "codes": codes}
    dimensions['teachings']['hierarchy'] = load_teaching_hierarchy(codebook)
    dimensions['teachings'].update(reader_navigation(dimensions['teachings'], passages))
    out_passages = []
    for p in passages:
        q = {k: v for k, v in p.items() if not k.startswith("_")}
        for dim in DIMS.values():
            q[dim] = [{k: v for k, v in item.items() if not k.startswith("_")} for item in p[dim]]
        out_passages.append(q)
    meta = {
        "schema": 2,
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "coder": "Codex assistant: Matthew 5–28, Mark, Luke, John. Matthew 1–4 retained from Claude Fable 5.2 as attributed in the handoff, then source-checked by Codex.",
        "review_status": "Sequential assistant-coded draft; structurally checked, not independently or human reviewed",
        "method": "Direct reading with an extensible codebook. Broad families organize distinct teaching codes; no forced merging or numeric caps. V1 model classifications were not reused.",
        "coding_files": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in [CODING / 'codebook.txt', *sorted((CODING / 'passages').glob('*.txt')),
                                   *sorted(CODING.glob('unbundling-*.json')),
                                   *sorted(CODING.glob('taxonomy-*.json')),
                                   *sorted(CODING.glob('teaching-hierarchy.json'))]},
        "coding_policy": {
            "atomic_teachings": "Every separately supported instruction or condemned wrongdoing receives its own code. Broad principles do not substitute for explicitly named items or imply unspecified children.",
            "adultery": "Explicit prohibitions and condemned vice lists count. Divorce/remarriage applications are kept under no-divorce and excluded from no-adultery by user decision (2026-11-17). Their source wording and conditions remain intact.",
            "audit": "gospel-coding/unbundling-2026-11-17.json",
            "taxonomy": "Reader taxonomy (2026-11-26): one counted primary home; See also routes never change weights. See taxonomy/reader-release.md and gospel-coding/taxonomy-reader-2026-11-26.json.",
        },
        "source": {k: v for k, v in source.items() if k != "books"},
        "books": [{"name": b, "verses": len(source["books"][b]),
                   "passages": sum(1 for p in passages if p["book"] == b)} for b in BOOKS],
        "modes": {"direct": "Stated outright as a command, saying, blessing or woe",
                  "parable": "Conveyed through a parable or figure",
                  "narrative": "Shown by what people do and how the narrative treats it"},
        "counting": "One association per passage and code after mode filtering. Family weights sum child-code weights, not distinct passages. Cited-verse weights count the union of evidence positions within each code. A passage can carry several codes; percentages are shares of visible code associations, not shares of Gospel text.",
        "parallels": "Marked parallel keys are approximate and incomplete, not a full harmonization. Optional grouping counts each key/code once; cited-verse weighting uses the largest evidence span among its accounts. Unmarked accounts remain separate.",
    }
    data = {"meta": meta, "dimensions": dimensions, "passages": out_passages}
    tmp = OUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    tmp.replace(OUT)
    print(f"Published {OUT.relative_to(ROOT)}: {len(out_passages)} passages; " +
          ", ".join(f"{len(dimensions[d]['codes'])} {d}" for d in DIMS.values()))


def main():
    commands = {"show": cmd_show, "check": cmd_check, "stats": cmd_stats,
                "parallels": cmd_parallels, "build": cmd_build}
    if len(sys.argv) < 2 or sys.argv[1] not in commands:
        print(__doc__)
        return 2
    try:
        commands[sys.argv[1]](sys.argv[2:])
    except CodingError as error:
        print(f"ERROR {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
