#!/usr/bin/env python3
"""Offline v2 coverage, evidence, provenance and compiler/publication checks.

These tests detect structural errors, not interpretive truth or completeness.
"""
import hashlib
import json
from collections import Counter
from pathlib import Path
from gospel_coding import load_coding, DIMS, MODES

root = Path(__file__).resolve().parents[2]
data = json.loads((root / 'gospel-explorer/data.json').read_text())
source, codebook, coded, warnings = load_coding(require_complete=True)
assert not warnings, warnings
assert data['meta']['schema'] == 2
assert data['meta']['source']['sha256'] == source['sha256']
assert 'not independently or human reviewed' in data['meta']['review_status']
assert 'caps' not in data['meta']
assert len({p['id'] for p in data['passages']}) == len(data['passages'])
for name, digest in data['meta']['coding_files'].items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest, f'Stale build: {name}'
assert len(coded) == len(data['passages'])
for parsed, published in zip(coded, data['passages']):
    expected = {k: v for k, v in parsed.items() if not k.startswith('_')}
    for dim in DIMS.values():
        expected[dim] = [{k: v for k, v in i.items() if not k.startswith('_')} for i in parsed[dim]]
    assert expected == published, f"Stale or changed publication: {published['id']}"
for book, verses in source['books'].items():
    passages = [p for p in data['passages'] if p['book'] == book]
    assert [v for p in passages for v in p['verses']] == verses, book
    for p in passages:
        assert p['start'] == p['verses'][0]['id'] and p['end'] == p['verses'][-1]['id']
        assert p['topics'] and p['coding']['coder']
        actual_line = (root / p['coding']['file']).read_text().splitlines()[p['coding']['line'] - 1]
        assert actual_line.startswith('@ '), p['id']
        allowed = {v['id']: v for v in p['verses']}
        for dim in DIMS.values():
            known = {c['id'] for c in data['dimensions'][dim]['codes']}
            for item in p[dim]:
                assert item['code'] in known, (p['id'], item['code'])
                assert item['evidence'] and set(item['evidence']) <= allowed.keys(), p['id']
                assert len(item['evidence']) == len(set(item['evidence']))
                if dim in ('teachings', 'virtues'):
                    assert item['mode'] in MODES.values()
                    assert any(allowed[v]['text'] for v in item['evidence']), p['id']
                if dim == 'teachings':
                    assert item['text'].strip()
for tag, dim in DIMS.items():
    vocabulary = data['dimensions'][dim]
    groups = {g['id']: g for g in vocabulary['groups']}
    codes = {c['id']: c for c in vocabulary['codes']}
    assert len(groups) == len(vocabulary['groups']) and len(codes) == len(vocabulary['codes'])
    assert all(c == codebook.codes[tag][c['id']] and c['group'] in groups for c in codes.values())
    used = {i['code'] for p in data['passages'] for i in p[dim]}
    assert used == codes.keys(), dim
    if dim == 'teachings':
        assert all((g['realm'], g['kind']) in {('world', 'conduct'), ('god', 'doctrine'), ('god', 'devotion')} for g in groups.values())
    if dim == 'virtues':
        assert all(g['sphere'] in ('world', 'god') and g['polarity'] in ('virtue', 'vice') for g in groups.values())
    associations = sum(len({i['code'] for i in p[dim]}) for p in data['passages'])
    print(f'{dim}: {len(groups)} groups, {len(codes)} used codes, {associations} passage/code associations')

# Regressions for distinctions lost or at risk in the previous approach.
teachings = {c['id'] for c in data['dimensions']['teachings']['codes']}
for a, b in [('be-gentle', 'make-peace'), ('pure-heart', 'seek-righteousness'),
             ('show-compassion', 'show-mercy'), ('binding-loosing', 'jesus-son-of-god'),
             ('sanctified-in-truth', 'life-as-knowing-god'), ('life-given-for-others', 'death-as-ransom'),
             ('treasure-old-and-new', 'new-wine'), ('law-endures', 'law-fulfilled')]:
    assert a in teachings and b in teachings and a != b
assert next(v for p in data['passages'] if p['book'] == 'Luke' for v in p['verses'] if v['id'] == '17:36')['text'] == ''
assert len(data['passages']) == 401
print(f"PASS: {len(data['passages'])} passages; {sum(len(v) for v in source['books'].values())} source positions preserved, including notes. No numeric code caps.")
