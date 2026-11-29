#!/usr/bin/env python3
"""Regression checks for reviewed, source-supported atomic teaching assignments.

This checks an explicit reviewed expectation set, not all semantic completeness.
Run after gospel_coding.py build. No model or network calls.
"""
import json
from pathlib import Path
from gospel_coding import DIMS, MODES, load_coding, parse_refs

root = Path(__file__).resolve().parents[2]
audit_path = root / 'gospel-coding/unbundling-2026-11-17.json'
audit = json.loads(audit_path.read_text())
source, codebook, coded, warnings = load_coding(require_complete=True)
published = json.loads((root / 'gospel-explorer/data.json').read_text())
passages = {(p['book'], p['start']): p for p in coded}
public = {(p['book'], p['start']): p for p in published['passages']}
assert len(passages) == len(coded)
assert len({(e['book'], e['start']) for e in audit['edits']}) == len(audit['edits'])

def codes(p, tag='T'):
    return {i['code'] for i in p[DIMS[tag]]}

for edit in audit['edits']:
    key = (edit['book'], edit['start'])
    p = passages[key]
    added = set()
    for line in edit['add']:
        tag, rest = line.split(' ', 1)
        cid, mode, refs, text = [s.strip() for s in rest.split('|')]
        added.add((tag, cid))
        expected = {'code': cid, 'mode': MODES[mode],
                    'evidence': parse_refs(refs, p['verses'], f'audit:{key}'), 'text': text}
        matches = [{k: v for k, v in i.items() if not k.startswith('_')}
                   for i in p[DIMS[tag]] if i['code'] == cid]
        assert expected in matches, (key, line)
        assert expected in public[key][DIMS[tag]], ('Stale publication', key, line)
    for target in edit['remove']:
        tag, cid = target.split(' ', 1)
        if (tag, cid) not in added:
            assert cid not in codes(p, tag), (key, target)

expected_adultery = {tuple(k) for k in audit['adultery_passages']}
actual_adultery = {k for k, p in passages.items() if 'no-adultery' in codes(p)}
assert actual_adultery == expected_adultery, actual_adultery ^ expected_adultery
assert len(actual_adultery) == 6
for key in map(tuple, audit['excluded_adultery_applications']):
    assert 'no-divorce' in codes(passages[key])
    assert 'no-adultery' not in codes(passages[key])
    assert 'adultery' not in codes(passages[key], 'V')
for key in [('John', '7:53'), ('Luke', '18:9')]:
    assert 'no-adultery' not in codes(passages[key]), 'Do not convert a mere accusation or rejected speaker into an endorsed prohibition'
for key in [('Matthew', '19:16'), ('Mark', '10:17'), ('Luke', '18:18')]:
    assert {'no-adultery', 'no-murder', 'no-theft', 'no-false-accusation', 'honor-parents'} <= codes(passages[key]), key
assert 'love-neighbor' in codes(passages['Matthew', '19:16'])
assert 'no-defraud' in codes(passages['Mark', '10:17'])
assert not {'no-adultery', 'no-murder', 'no-theft'} & codes(passages['Matthew', '5:17']), 'Generic commandments must not generate unmentioned children'
assert {'feed-hungry', 'give-drink', 'welcome-strangers', 'clothe-needy', 'visit-sick', 'visit-prisoners'} <= codes(passages['Matthew', '25:31'])
assert {'practice-justice', 'show-mercy', 'do-not-neglect-faith'} <= codes(passages['Matthew', '23:23'])
assert {'practice-justice', 'love-god'} <= codes(passages['Luke', '11:37'])
for key in [('Matthew', '6:5'), ('Luke', '11:1')]:
    assert {'pray-to-father', 'pray-hallowed-name', 'pray-kingdom', 'pray-gods-will', 'pray-daily-bread', 'pray-forgiveness', 'pray-against-temptation', 'pray-deliverance-from-evil'} <= codes(passages[key])
assert {'make-disciples', 'baptize-disciples', 'teach-obedience'} <= codes(passages['Matthew', '28:16'])
for key in [('Matthew', '22:15'), ('Mark', '12:13'), ('Luke', '20:20')]:
    assert {'render-caesar', 'render-to-god'} <= codes(passages[key])
assert codebook.groups['T'][codebook.codes['T']['render-caesar']['group']]['realm'] == 'world'
assert codebook.groups['T'][codebook.codes['T']['render-to-god']['group']]['realm'] == 'god'
retired = {'no-lust-adultery', 'no-anger-contempt', 'care-for-least', 'lend-give-freely', 'lords-prayer'}
assert not retired & {c['id'] for c in published['dimensions']['teachings']['codes']}
print(f"PASS: {len(audit['edits'])} reviewed pericope edits; each atomic assignment/evidence checked, six adultery passages, divorce exclusions, no generic-to-unmentioned-child expansion.")
