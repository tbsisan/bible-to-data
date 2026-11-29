#!/usr/bin/env python3
"""Prepare, extract, consolidate, and publish a resumable Gospel dataset.

Without --run, only source preparation and prompt assembly happen. Cached
validated responses are reused. Raw artifacts stay outside the served folder.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
import urllib.request
import zipfile
from collections import Counter
from pathlib import Path

from openrouter_transport import call_openrouter

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "external-data/raw-untracked/gospel-explorer"
RUNS = ROOT / "external-data/derived-untracked/gospel-explorer"
OUT = ROOT / "gospel-explorer/data.json"
BOOKS = {"MAT": "Matthew", "MRK": "Mark", "LUK": "Luke", "JHN": "John"}
CAPS = {"teachings": 100, "topics": 500, "themes": 100}
SOURCE_URL = "https://ebible.org/Scriptures/engwebp_usfm.zip"
MODEL = "openai/gpt-4.1-mini"


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def load_credentials():
    if os.environ.get("OPENROUTER_API_KEY"):
        return
    # Load only the required variable; never print or copy environment files.
    for path in (ROOT / ".env.local", Path.home() / "Projects/model-labs/.env.local"):
        if path.exists():
            match = re.search(r"(?m)^(?:export\s+)?OPENROUTER_API_KEY\s*=\s*(.+)$", path.read_text())
            if match:
                os.environ["OPENROUTER_API_KEY"] = match.group(1).strip().strip("\"'")
                return
    raise RuntimeError("Set OPENROUTER_API_KEY in the environment or project .env.local")


def clean_usfm(text):
    text = re.sub(r"\\\+?w\s+([^|\\]+)(?:\|[^\\]*)?\\\+?w\*", r"\1", text)
    text = re.sub(r"\\(?:f|x)\s.*?\\(?:f|x)\*", "", text, flags=re.S)
    text = re.sub(r"\\\+?[a-z][a-z0-9]*\*?\s*", " ", text)
    return " ".join(text.split())


def prepare():
    archive = RAW / "engwebp_usfm.zip"
    if not archive.exists():
        archive.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(SOURCE_URL, timeout=60) as response:
            archive.write_bytes(response.read())
    result = {}
    with zipfile.ZipFile(archive) as z:
        for code, book in BOOKS.items():
            name = next(n for n in z.namelist() if f"-{code}" in n and n.endswith(".usfm"))
            source = z.read(name).decode("utf-8-sig")
            chapter = None
            verses = []
            tokens = list(re.finditer(r"\\(c|v)\s+(\d+)\b", source))
            for i, token in enumerate(tokens):
                kind, number = token.groups()
                if kind == "c":
                    chapter = int(number)
                    continue
                end = tokens[i + 1].start() if i + 1 < len(tokens) else len(source)
                fragment = source[token.end():end]
                notes = []
                for note in re.findall(r"\\f\s+.*?\\f\*", fragment, re.S):
                    body = re.search(r"\\ft\s+(.*?)\\f\*", note, re.S)
                    if body:
                        notes.append(clean_usfm(body.group(1)))
                text = clean_usfm(fragment)
                if (not text and not notes) or "\\" in text or 'strong="' in text:
                    raise ValueError(f"Malformed source verse: {book} {chapter}:{number}")
                verses.append({"id": f"{chapter}:{number}", "chapter": chapter,
                               "verse": int(number), "text": text, "notes": notes})
            if len({v["id"] for v in verses}) != len(verses):
                raise ValueError(f"Duplicate source verse in {book}")
            result[book] = verses
    source = {"translation": "World English Bible (Protestant Edition)", "abbreviation": "WEBP",
              "url": SOURCE_URL, "license": "Public domain", "retrieved_at": now(),
              "sha256": hashlib.sha256(archive.read_bytes()).hexdigest(), "books": result}
    existing = RUNS / "source.json"
    if existing.exists():
        old = json.loads(existing.read_text())
        if old["sha256"] == source["sha256"]:
            source["retrieved_at"] = old["retrieved_at"]
    save(existing, source)
    print("Source:", ", ".join(f"{b} {len(v)} verses" for b, v in result.items()), flush=True)
    return source


def request(label, prompt, model, run, validator, max_tokens=24000, attempt=0):
    thinking_effort = "off" if model.endswith(":free") else None
    digest = hashlib.sha256((model + prompt + ("|reasoning=off" if thinking_effort else "")).encode()).hexdigest()
    base = RUNS / "runs" / f"{label}-{digest[:10]}"
    validated = base.with_suffix(".validated.json")
    base.parent.mkdir(parents=True, exist_ok=True)
    base.with_suffix(".prompt.md").write_text(prompt, encoding="utf-8")
    if not base.with_suffix(".request.json").exists():
        save(base.with_suffix(".request.json"), {"model": model, "temperature": 0,
             "max_tokens": max_tokens, "timeout": 600, "reasoning": thinking_effort, "prompt_sha256": digest})
    if validated.exists():
        value = json.loads(validated.read_text())
        validator(value)
        print(f"Cached {label}", flush=True)
        return value
    if not run:
        return None
    load_credentials()
    rawpath = base.with_suffix(".response.json")
    if rawpath.exists():
        raw = json.loads(rawpath.read_text())
        content = raw["choices"][0]["message"]["content"]
    else:
        print(f"Requesting {label}: {model}", flush=True)
        for retry in range(4):
            try:
                content, usage, raw = call_openrouter(prompt=prompt, model=model, temperature=0,
                     thinking_effort=thinking_effort, max_tokens=max_tokens, timeout=600)
                break
            except RuntimeError as exc:
                save(base.with_suffix(".transport-error.json"), {"error": str(exc), "at": now(), "attempt": retry+1})
                if "in_flight_budget_exhausted" not in str(exc) or retry == 3:
                    raise
                print(f"In-flight budget retry for {label} in 30 seconds", flush=True)
                time.sleep(30)
        save(rawpath, raw)
        base.with_suffix(".response.txt").write_text(content, encoding="utf-8")
        save(base.with_suffix(".usage.json"), {"model": model, "usage": usage, "completed_at": now()})
    try:
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", content.strip())
        value = json.loads(cleaned)
        # A root passage array is equivalent JSON formatting, not new content.
        if isinstance(value, list) and label.startswith("passages-"):
            value = {"passages": value}
        validator(value)
    except Exception as exc:
        save(base.with_suffix(".validation-error.json"), {"error": str(exc)})
        if run and attempt < 2:
            repair = (prompt + "\n\nYour previous output failed validation: " + str(exc) +
                      "\nCorrect that error and all similar errors. Return the COMPLETE JSON, with no omissions.\nPREVIOUS OUTPUT:\n" + content)
            if label.startswith(("taxonomy-", "assign-")):
                repair += "\nEND PREVIOUS OUTPUT. Follow the original task and its limits. If output was truncated, consolidate and shorten it; do not reproduce an overlong list. Return only complete JSON."
            return request(label + "-correction", repair, model, run, validator, max_tokens, attempt+1)
        raise
    save(validated, value)
    print(f"Validated {label}", flush=True)
    return value


def validate_extraction(value, book, verses):
    rows = value.get("passages")
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"{book}: no passages")
    positions = {v["id"]: i for i, v in enumerate(verses)}
    cursor = 0
    for row in rows:
        start, end = positions.get(row.get("start")), positions.get(row.get("end"))
        if start != cursor or end is None or end < start:
            raise ValueError(f"{book}: gap, overlap, or invalid range at {row.get('start')}–{row.get('end')}; expected {verses[cursor]['id']}")
        cursor = end + 1
        if not isinstance(row.get("title"), str) or not row["title"].strip():
            raise ValueError("Missing passage title")
        allowed = set(positions) & {v["id"] for v in verses[start:end+1]}
        for dim in CAPS:
            if not isinstance(row.get(dim), list):
                raise ValueError(f"Missing array {dim}")
            for item in row[dim]:
                if not isinstance(item.get("label"), str) or not item["label"].strip():
                    raise ValueError(f"Invalid {dim} label")
                evidence = item.get("evidence")
                if not isinstance(evidence, list) or not evidence or not set(evidence) <= allowed:
                    raise ValueError(f"Evidence outside passage: {item}")
                if dim == "teachings" and item.get("explicit") not in (True, False):
                    raise ValueError("Teaching needs explicit boolean")
                if dim == "themes" and not isinstance(item.get("description"), str):
                    raise ValueError("Theme needs relational description")
    if cursor != len(verses):
        raise ValueError(f"{book}: uncovered final verses")


def extract_book_legacy(book, verses, model, run):
    source = "\n".join(f"{v['id']} {v['text']}" +
             (" [Source notes: " + "; ".join(v["notes"]) + "]" if v["notes"] else "") for v in verses)
    prompt = f"""Analyze the complete Gospel of {book}, World English Bible.
Return ONLY a JSON object with a passages array. Partition EVERY supplied verse
into contiguous nonoverlapping coherent pericopes. Preserve whole stories,
parables and connected arguments. Cover narrative and genealogies too, with
empty teaching arrays when no defensible lesson is present. Do not manufacture
moral commands from every action. A pericope may cross chapter boundaries.

Each passage: {{"title":"short title","start":"1:1","end":"1:17",
"teachings":[{{"label":"Complete standalone teaching sentence.","explicit":true,"evidence":["1:1"]}}],
"topics":[{{"label":"subject noun phrase","evidence":["1:1"]}}],
"themes":[{{"label":"relational synthesis title","description":"How at least two distinct ideas relate in this passage.","evidence":["1:1"]}}]}}.

Teachings: 0–5 concise, atomic, substantive lessons per pericope, including
theological claims, promises and warnings where supported. State actor, scope
and conditions. Never turn a specific instruction into a universal obligation.
Explicit means directly stated by Jesus/narrator; inferred lessons are false.
Topics: 1–5 concrete subjects addressed by the passage, not incidental objects.
Themes: 0–2 syntheses connecting distinct topics or teachings; a bare subject
is not a theme. Do not duplicate topics as teachings. Reuse consistent wording
where semantically equivalent. Evidence must contain exact supplied verse IDs
INSIDE the passage. Source notes are context, not new verses. Output ranges
must begin at {verses[0]['id']} and end at {verses[-1]['id']} with no gaps.

SOURCE\n{source}"""
    return request(f"extract-{book.lower()}", prompt, model, run,
                   lambda value: validate_extraction(value, book, verses))


def expand_evidence(value, verses):
    """Explicit formatting normalization: expand valid range citations only."""
    positions = {v["id"]: i for i, v in enumerate(verses)}
    for row in value.get("passages", []):
        for dim in CAPS:
            for item in row.get(dim, []):
                expanded = []
                for ref in item.get("evidence", []):
                    match = re.fullmatch(r"(\d+):(\d+)[–-](?:(\d+):)?(\d+)", ref)
                    if not match:
                        expanded.append(ref)
                        continue
                    c, v, ec, ev = match.groups()
                    start, end = f"{c}:{v}", f"{ec or c}:{ev}"
                    if start not in positions or end not in positions or positions[end] < positions[start]:
                        raise ValueError(f"Invalid evidence range: {ref}")
                    expanded.extend(v["id"] for v in verses[positions[start]:positions[end]+1])
                item["evidence"] = list(dict.fromkeys(expanded))


def extract_book(book, verses, model, run):
    source = "\n".join(f"{v['id']} {v['text']}" for v in verses)
    def check_partition(value):
        rows = value.get("passages")
        if not isinstance(rows, list) or not rows:
            raise ValueError("Missing passages")
        positions = {v["id"]: i for i, v in enumerate(verses)}
        cursor = 0
        for row in rows:
            start, end = positions.get(row.get("start")), positions.get(row.get("end"))
            if start != cursor or end is None or end < start:
                raise ValueError(f"Gap/overlap at {row}; expected start {verses[min(cursor, len(verses)-1)]['id']}")
            if not isinstance(row.get("title"), str):
                raise ValueError("Missing title")
            cursor = end + 1
        if cursor != len(verses):
            raise ValueError("Final verses omitted")
    partition_prompt = f"""Partition the COMPLETE Gospel
of {book} into coherent pericopes: individual stories, parables, connected
arguments or discrete teaching units. Return ONLY JSON
{{"passages":[{{"title":"title","start":"1:1","end":"1:17"}}]}}.
Use every supplied verse exactly once in source order: first start {verses[0]['id']},
last end {verses[-1]['id']}; no gaps, overlaps or out-of-order rows. A passage
may cross chapters. Separate different miracles/stories. Divide long discourses
at genuine subject changes. Normally 3–35 verses per unit, longer only when
the coherent argument requires it. Do not extract labels yet. Do not omit
genealogies, transitional narrative, or verses lacking teachings.
SOURCE\n{source}"""
    partition_model = model
    try:
        partition = request(f"partition-{book.lower()}", partition_prompt, model, run, check_partition, max_tokens=16000)
    except ValueError:
        # Use an independently generated partition after bounded corrections
        # fail; never drop or invent a verse to force coverage to pass.
        partition = request(f"partition-{book.lower()}-fallback", partition_prompt,
                            "google/gemini-3.1-flash-lite", run, check_partition, max_tokens=16000)
        partition_model = "google/gemini-3.1-flash-lite"
    if partition is None:
        return None
    positions = {v["id"]: i for i, v in enumerate(verses)}
    completed = []
    for offset in range(0, len(partition["passages"]), 8):
        rows = partition["passages"][offset:offset+8]
        envelopes = []
        batch_verses = []
        for row in rows:
            text = verses[positions[row["start"]]:positions[row["end"]]+1]
            batch_verses.extend(text)
            envelopes.append({**row, "verses": text})
        prompt = f"""Extract Gospel teachings, topics and themes from the following
{len(rows)} COMPLETE pericopes in {book}, World English Bible. Return ONLY JSON
{{"passages":[{{"title":"supplied title","start":"supplied start","end":"supplied end",
"teachings":[{{"label":"Complete concise teaching sentence.","explicit":true,"evidence":["1:1"]}}],
"topics":[{{"label":"subject noun phrase","evidence":["1:1"]}}],
"themes":[{{"label":"Relational synthesis title","description":"How distinct ideas relate.","evidence":["1:1"]}}]}}]}}.
Return every supplied passage in order, preserving exact start/end/title.
Teachings: 0–5 substantive, atomic, standalone lessons (including theological
claims, promises and warnings), typically 3–12 words, preserving necessary
actors, scope, conditions and force. Never extract mere plot summaries or
universal commands from particular actions. No vague pronouns. Explicit is
true for directly stated teaching, false for an inferred narrative lesson.
Topics: 1–5 subjects actually addressed, not incidental objects. Themes: 0–2
syntheses connecting at least two distinct teachings/topics; descriptions
name that relation. Empty teachings/themes are appropriate for genealogies
and passages without supported lessons. Reuse consistent equivalent wording.
Evidence: exact individual supplied verse IDs inside that passage; no ranges,
invented verses or citations from neighboring passages. Source notes remain
context only. Input:\n{json.dumps(envelopes, ensure_ascii=False)}"""
        def check_batch(value):
            expand_evidence(value, batch_verses)
            if [(r.get("start"), r.get("end")) for r in value.get("passages", [])] != [(r["start"], r["end"]) for r in rows]:
                raise ValueError("Passage boundaries changed or a supplied passage was omitted")
            validate_extraction(value, book, batch_verses)
        extraction_model = model
        try:
            result = request(f"passages-{book.lower()}-{offset+1:03d}", prompt, model, run, check_batch, max_tokens=9000)
        except ValueError:
            extraction_model = "google/gemini-3.1-flash-lite"
            result = request(f"passages-{book.lower()}-{offset+1:03d}-fallback", prompt,
                             extraction_model, run, check_batch, max_tokens=9000)
        if result is None:
            return None
        for row in result["passages"]:
            row["extraction_model"] = extraction_model
        completed.extend(result["passages"])
    result = {"passages": completed, "partition_model": partition_model}
    validate_extraction(result, book, verses)
    return result


def validate_groups(value, count, cap):
    groups = value.get("groups")
    if not isinstance(groups, list) or not 0 < len(groups) <= cap:
        raise ValueError(f"Consolidation requires 1–{cap} groups")
    members = []
    labels = []
    for group in groups:
        if not isinstance(group.get("label"), str) or not group["label"].strip():
            raise ValueError("Invalid canonical label")
        if not isinstance(group.get("description"), str):
            raise ValueError("Missing canonical definition")
        if not isinstance(group.get("members"), list) or not group["members"]:
            raise ValueError("Empty canonical group")
        if any(type(n) is not int for n in group["members"]):
            raise ValueError("Member IDs must be integers")
        members.extend(group["members"])
        labels.append(group["label"].strip().casefold())
    if sorted(members) != list(range(count)):
        raise ValueError("Every source label must appear exactly once; no dropping or duplicates")
    if len(set(labels)) != len(labels):
        raise ValueError("Duplicate canonical labels")


def consolidate_legacy(dim, originals, model, run):
    cap = CAPS[dim]
    labels = list(originals)
    if len(labels) <= cap:
        return [{"label": label, "description": originals[label].get("description", label),
                 "members": [i]} for i, label in enumerate(labels)]
    prompt = f"""Consolidate a Gospel {dim} vocabulary into AT MOST {cap} canonical
families. Return ONLY JSON {{"groups":[{{"label":"canonical label",
"description":"precise scope and distinctions retained in the members",
"members":[0,1]}}]}}. Every input integer ID must appear exactly once. No
discarding, no duplicates, no inventing source IDs. Merge synonyms first, then
related lessons at an explicitly broader family level if needed to meet the
cap. The original wording and evidence will remain visible under each family.
Do not imply every passage supports every variant in its family. Preserve
distinct actors, objects, conditions and theological force in the definition.
For teachings, canonical labels must be substantive standalone sentences,
not subjects or virtue names. Topics remain subject noun phrases. Themes
remain relations between ideas. Group names must be distinct, concise and
understandable. Make useful families; avoid a grab-bag Other category.
Aim for near the cap rather than collapsing everything into broad headings.
INPUT: {json.dumps([{'id': i, 'label': label, 'description': originals[label].get('description', '')} for i, label in enumerate(labels)], ensure_ascii=False)}"""
    fallback_model = "nvidia/nemotron-3-ultra-550b-a55b:free"
    fallback_label = f"consolidate-{dim}-budget-fallback"
    digest = hashlib.sha256((fallback_model + prompt).encode()).hexdigest()
    fallback_cached = (RUNS / "runs" / f"{fallback_label}-{digest[:10]}.validated.json").exists()
    consolidation_model = model
    try:
        if fallback_cached:
            raise RuntimeError("Use cached budget fallback")
        result = request(f"consolidate-{dim}", prompt, model, run,
                         lambda value: validate_groups(value, len(labels), cap))
    except RuntimeError as exc:
        if not (fallback_cached or "HTTP 402" in str(exc)):
            raise
        consolidation_model = fallback_model
        result = request(fallback_label, prompt, fallback_model, run,
                         lambda value: validate_groups(value, len(labels), cap))
    if not result:
        return None
    for group in result["groups"]:
        group["_consolidation_model"] = consolidation_model
    return result["groups"]


def consolidate(dim, originals, model, run):
    """LLM defines bounded families, then maps labels in exact-ID batches.

    Asking for thousands of memberships in one response proved unreliable.
    Splitting definitions from assignments bounds output and checks every ID.
    """
    labels = list(originals)
    cap = CAPS[dim]
    seed_path = ROOT / f"gospel-{'teaching' if dim == 'teachings' else 'theme'}-families.json" if dim != "topics" else None
    seed = json.loads(seed_path.read_text()) if seed_path and seed_path.exists() else None
    seed_digest = hashlib.sha256(json.dumps(seed["families"], sort_keys=True).encode()).hexdigest() if seed else None
    mapping_cache = RUNS / f"{dim}-canonical-mapping.json"
    if mapping_cache.exists():
        cached = json.loads(mapping_cache.read_text())
        if cached.get("original_labels") == labels:
            validate_groups(cached, len(labels), cap)
            matches_seed = not seed or cached.get("seed_sha256") == seed_digest
            if matches_seed and (dim != "teachings" or all(g["label"].endswith(".") for g in cached["groups"])):
                print(f"Cached complete {dim} mapping", flush=True)
                return cached["groups"]
    if len(labels) <= cap:
        return [{"label": label, "description": originals[label].get("description", label),
                 "members": [i]} for i, label in enumerate(labels)]
    consolidation_model = "qwen/qwen3.8-27b:free"
    def free_request(label, text, validator, max_tokens):
        failures = []
        for candidate in dict.fromkeys((consolidation_model, "qwen/qwen3.8-27b:free", "nvidia/nemotron-3-super-120b-a12b:free", "nvidia/nemotron-3.5-lightning:free")):
            try:
                return request(label, text, candidate, run, validator, max_tokens), candidate
            except RuntimeError as exc:
                if not any(code in str(exc) for code in ("HTTP 402", "HTTP 429", "HTTP 503", "HTTP 502")):
                    raise
                failures.append(str(exc))
                print(f"Free provider unavailable for {label}; trying next model", flush=True)
            except (ValueError, TypeError, KeyError) as exc:
                failures.append(str(exc))
                print(f"Free model exhausted validation corrections for {label}; trying next model", flush=True)
        raise RuntimeError("All free consolidation providers unavailable: " + "; ".join(failures))
    target = 200 if dim == "topics" else cap
    prompt = f"""Design a canonical vocabulary for Gospel {dim}, combining
synonymous or related extracted labels into useful families. Return ONLY JSON
{{"families":[{{"label":"canonical label","description":"short precise scope"}}]}}.
Use approximately {target} families, never more than {target}; prefer a detailed
vocabulary rather than a handful of broad headings. Do NOT return memberships
yet. Labels must be unique. Each description is at most 20 words.
For teachings, produce 70–100 families. Each canonical label MUST end with a
period and be a substantive standalone sentence with a predicate
expressing a lesson or claim, not a topic or vague statement of importance.
Invalid teaching labels: "Jesus' authority", "Prayer", "Teachings on wealth".
Valid teaching label: "Disciples should pray persistently and trust God's care."
Retain meaningful distinctions in actor, object, modality and conditions.
Topics are subject noun phrases. Themes express relations between distinct
ideas. Original wording and evidence remain visible beneath each family.
Avoid catch-all Other or Miscellaneous families. The definition can explicitly
say the family includes differing narrower cases; never pretend all members
are exact synonyms. Input labels:\n{json.dumps(labels, ensure_ascii=False)}
END INPUT LABELS.
FINAL INSTRUCTION: These are source labels to COMBINE, not to echo.
Return ONLY the families JSON object, with exactly {90 if dim != 'topics' else 200}
canonical families. Count the entries before finishing. Do not return hundreds
of lightly reworded inputs. Each description is at most 12 words. Teaching
labels are complete sentences ending in a period; topic labels are nouns;
theme labels express relationships. STOP after the closing JSON brace."""
    def check_families(value):
        families = value.get("families")
        minimum = 70 if dim == "teachings" else 1
        if not isinstance(families, list) or not minimum <= len(families) <= target:
            raise ValueError(f"Need {minimum}–{target} families; received {len(families) if isinstance(families, list) else 'no array'}. Merge excess families; do not exceed the cap.")
        names = []
        for f in families:
            if not isinstance(f.get("label"), str) or not f["label"].strip() or not isinstance(f.get("description"), str):
                raise ValueError("Every family needs a label and description")
            names.append(f["label"].strip().casefold())
            if dim == "teachings" and not f["label"].rstrip().endswith("."):
                raise ValueError("Teaching labels must be complete substantive sentences ending with a period, not topic headings.")
        if len(set(names)) != len(names):
            raise ValueError(f"Duplicate family names: {[name for name, count in Counter(names).items() if count > 1]}. Merge duplicates into one family definition.")
    if seed:
        check_families(seed)
        taxonomy, taxonomy_model = seed, seed["model"]
        print(f"Using recorded LLM {dim} vocabulary: {len(seed['families'])} families", flush=True)
    else:
        taxonomy, taxonomy_model = free_request(f"taxonomy-{dim}", prompt, check_families, 12000)
    if taxonomy is None:
        return None
    families = taxonomy["families"]
    group_defs = [{"group": i, **f} for i, f in enumerate(families)]
    def assign(offset):
        batch = [{"id": i, "label": labels[i]} for i in range(offset, min(offset+100, len(labels)))]
        ids = [b["id"] for b in batch]
        assignment_prompt = f"""Map each Gospel {dim} input label to exactly ONE
of the supplied canonical families. Choose the closest semantic family, paying
attention to actor, action, object, condition and theological claim. Original
wording will be kept; related variants may share a family without being exact
synonyms. Return ONLY JSON {{"assignments":[[input_id,group_id],...]}}.
Return every supplied input ID exactly once, no omissions, duplicates, extra
IDs, or invented groups. Output only the integer pairs, no explanations.
FAMILIES: {json.dumps(group_defs, ensure_ascii=False)}
INPUT: {json.dumps(batch, ensure_ascii=False)}"""
        def check(value):
            pairs = value.get("assignments")
            if not isinstance(pairs, list) or any(not isinstance(p, list) or len(p)!=2 or any(type(n) is not int for n in p) for p in pairs):
                raise ValueError("Assignments must be integer [input_id, group_id] pairs")
            actual = [p[0] for p in pairs]
            if sorted(actual) != ids:
                counts = Counter(actual)
                raise ValueError(f"Missing IDs {sorted(set(ids)-set(actual))}; duplicate IDs {[i for i,n in counts.items() if n>1]}; extra IDs {sorted(set(actual)-set(ids))}")
            if any(not 0 <= p[1] < len(families) for p in pairs):
                raise ValueError("Invented group ID")
        result, assignment_model = free_request(f"assign-{dim}-{offset:04d}", assignment_prompt, check, 4000)
        return (result["assignments"], assignment_model) if result else None
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(assign, offset) for offset in range(0, len(labels), 100)]
        assignments = [job.result() for job in jobs]
    if any(a is None for a in assignments):
        return None
    used_models = sorted({taxonomy_model, *(assignment_model for batch, assignment_model in assignments)})
    groups = [{**f, "members": [], "_consolidation_model": used_models} for f in families]
    for batch, assignment_model in assignments:
        for source_id, group_id in batch:
            groups[group_id]["members"].append(source_id)
    groups = [g for g in groups if g["members"]]
    validate_groups({"groups": groups}, len(labels), cap)
    save(RUNS / f"{dim}-canonical-mapping.json", {"models": used_models, "groups": groups, "original_labels": labels, "seed_sha256": seed_digest})
    return groups


def publish(source, extracts, model, run):
    passages = []
    for book, extraction in extracts.items():
        positions = {v["id"]: i for i, v in enumerate(source["books"][book])}
        for index, row in enumerate(extraction["passages"]):
            start, end = row["start"], row["end"]
            passages.append({**row, "id": f"{book.lower()}-{index+1}", "book": book,
                 "reference": f"{book} {start}–{end}",
                 "verses": source["books"][book][positions[start]:positions[end]+1]})
    vocab = {}
    history = []
    original_sets = {}
    for dim in CAPS:
        originals = {}
        for passage in passages:
            for item in passage[dim]:
                originals.setdefault(item["label"], item)
        original_sets[dim] = originals
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {dim: pool.submit(consolidate, dim, originals, model, run)
                for dim, originals in original_sets.items()}
        consolidated = {dim: job.result() for dim, job in jobs.items()}
    for dim, cap in CAPS.items():
        originals = original_sets[dim]
        groups = consolidated[dim]
        if groups is None:
            return
        labels = list(originals)
        vocab[dim] = []
        mapping = {}
        for i, group in enumerate(groups):
            family_id = f"{dim[0]}-{i+1}"
            aliases = [labels[n] for n in group["members"]]
            vocab[dim].append({"id": family_id, "label": group["label"],
                   "description": group["description"], "aliases": aliases})
            mapping.update({label: family_id for label in aliases})
        for passage in passages:
            for item in passage[dim]:
                item["family_id"] = mapping[item["label"]]
        history.append({"dimension": dim, "raw_labels": len(originals), "canonical_families": len(groups),
                        "cap": cap, "llm_consolidated": len(originals) > cap,
                        "model": groups[0].get("_consolidation_model", model) if len(originals) > cap else None})
    usages = [json.loads(p.read_text()) for p in (RUNS / "runs").glob("*.usage.json")]
    costs = [u["usage"].get("cost") for u in usages]
    meta = {"generated_at": now(), "model": model, "review_status": "Unreviewed LLM first pass",
            "partition_models": {book: extraction.get("partition_model", model) for book, extraction in extracts.items()},
            "extraction_models": sorted({p.get("extraction_model", model) for p in passages}),
            "source": {k: v for k, v in source.items() if k != "books"},
            "books": [{"name": book, "verses": len(verses),
                       "passages": sum(p["book"] == book for p in passages)} for book, verses in source["books"].items()],
            "caps": CAPS, "consolidation": history,
            "cost_usd": sum(c for c in costs if isinstance(c, (int, float))),
            "cost_note": "Saved provider usage only; excludes cancelled/unsaved requests. Not a complete account invoice.",
            "requests": len(usages), "counting": "One association per passage and canonical family; percentages use all visible associations as denominator. Parallel Gospel accounts count separately."}
    value = {"meta": meta, "vocabularies": vocab, "passages": passages}
    # Publish only complete validated data with capped vocabularies.
    pending = OUT.with_suffix(".json.tmp")
    save(pending, value)
    pending.replace(OUT)
    save(RUNS / "manifest.json", meta)
    print(f"Published {len(passages)} passages; {history}; reported cost ${meta['cost_usd']:.4f}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true", help="Authorize live extraction/consolidation calls")
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()
    if OUT.exists() and json.loads(OUT.read_text()).get('meta', {}).get('schema', 1) >= 2:
        parser.error('This is the legacy v1 API pipeline and cannot replace v2 data. '
                     'Use gospel_coding.py build. The v1 release is archived separately.')
    source = prepare()
    if args.prepare_only:
        return
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        jobs = {book: pool.submit(extract_book, book, verses, args.model, args.run)
                for book, verses in source["books"].items()}
        extracts = {book: job.result() for book, job in jobs.items()}
    if all(extracts.values()):
        publish(source, extracts, args.model, args.run)
    else:
        print("Dry run: four prompts assembled; use --run to extract.")


if __name__ == "__main__":
    main()
