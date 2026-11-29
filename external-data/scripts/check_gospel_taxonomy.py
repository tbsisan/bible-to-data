#!/usr/bin/env python3
"""Regression checks for v3 and the subsequent reader release.

Checks that every reviewed item edit, realm move and category boundary in
gospel-coding/taxonomy-v3-2026-11-24.json still holds in the coding and in the
published data. Run after gospel_coding.py build. No model or network calls.
"""
import argparse
import json
from pathlib import Path
from gospel_coding import DIMS, MODES, load_coding, parse_refs

root = Path(__file__).resolve().parents[2]
manifest = json.loads((root / 'gospel-coding/taxonomy-v3-2026-11-24.json').read_text())
source, codebook, coded, warnings = load_coding(require_complete=True)
published = json.loads((root / 'gospel-explorer/data.json').read_text())
passages = {(p['book'], p['start']): p for p in coded}
public = {(p['book'], p['start']): p for p in published['passages']}
codes_T = codebook.codes['T']
groups_T = codebook.groups['T']


def home(cid):
    g = groups_T[codes_T[cid]['group']]
    return '/'.join([g['realm'], g['id']] if g['realm'] == 'world' else [g['realm'], g['kind'], g['id']])


def codes(p):
    return {i['code'] for i in p['teachings']}


# 1. Every reviewed item edit is present in the coding and the publication.
for edit in manifest['edits']:
    key = (edit['book'], edit['start'])
    p = passages[key]
    for line in edit['add']:
        tag, rest = line.split(' ', 1)
        cid, mode, refs, text = [s.strip() for s in rest.split('|')]
        expected = {'code': cid, 'mode': MODES[mode], 'evidence': parse_refs(refs, p['verses'], f'taxonomy:{key}'), 'text': text}
        assert expected in [{k: v for k, v in i.items() if not k.startswith('_')} for i in p[DIMS[tag]]], (key, line)
        assert expected in public[key][DIMS[tag]], ('Stale publication', key, line)
    for target in edit['remove']:
        tag, cid = target.split(' ', 1)
        assert cid not in codes(p), (key, target)

# 2. Realm moves and new codes.
for move in manifest['realm_moves']:
    expected_home = {'pray-for-persecutors':'world/neighbor', 'no-blasphemy':'world/speech',
                     'do-not-neglect-faith':'world/trust', 'suffering-not-guilt':'world/contempt'}.get(move['code'], move['to'])
    assert home(move['code']) == expected_home, (move['code'], home(move['code']))
for new in manifest['new_codes']:
    assert new['code'] in codes_T

# 3. Category boundaries that define the compassion space.
expected_members = {
    'neighbor': {'love-neighbor', 'neighbor-without-borders', 'golden-rule', 'love-one-another', 'lay-down-life-friends',
                 'love-enemies', 'do-good-to-enemies', 'bless-persecutors', 'pray-for-persecutors', 'show-mercy'},
    'help': {'show-compassion','visit-sick','visit-prisoners','give-to-poor','give-generously','feed-hungry','give-drink',
             'clothe-needy','give-to-askers','lend-willingly','lend-without-return','allow-needed-rest'},
    'welcome': {'welcome-strangers','host-those-who-cannot-repay','welcome-outcasts','welcome-children','do-not-hinder-children','accept-outsiders-good'},
    'protect': {'no-stumbling-blocks','do-not-exploit','no-abusing-dependents','no-heavy-burdens'},
    'repair': {'forgive-others','spare-others','restore-relationship','make-peace','reconcile-quickly','restore-offender','waive-rights-for-peace'},
    'priorities': {'mercy-over-ritual','commands-over-tradition','weightier-matters'},
}
for gid, members in expected_members.items():
    actual = {c for c, d in codes_T.items() if d['group'] == gid}
    assert actual == members, (gid, actual ^ members)

# 4. Single home: every used conduct teaching sits in exactly one navigation path.
dim = published['dimensions']['teachings']
world_groups = {g['id'] for g in dim['groups'] if g['realm'] == 'world'}
listed = [ch['group'] for n in dim['hierarchy'] for ch in n['children']]
assert len(listed) == len(set(listed))
assert set(listed) <= world_groups
used_world = [c for c in dim['codes'] if c['group'] in world_groups]
assert len({c['id'] for c in used_world}) == len(used_world)

# 5. Specific evidence decisions.
temple = [('Matthew', '21:12'), ('Mark', '11:12'), ('Luke', '19:45')]
for key in temple:
    assert 'house-of-prayer' in codes(passages[key]), key
exploit = {k for k, p in passages.items() if 'do-not-exploit' in codes(p)}
assert exploit == {('Matthew', '23:13'), ('Mark', '12:38'), ('Luke', '20:45')}, exploit
assert 'give-drink' in codes(passages['Matthew', '10:40'])
assert {'feed-hungry', 'clothe-needy'} <= codes(passages['Luke', '3:1'])
assert 'pray-for-persecutors' in codes(passages['Luke', '23:26'])
assert 'do-gods-will' in codes(passages['Luke', '8:19'])
for key in [('Matthew', '5:43'), ('Luke', '6:27')]:
    assert {'love-enemies', 'do-good-to-enemies', 'bless-persecutors', 'pray-for-persecutors'} <= codes(passages[key]), key
samaritan = codes(passages['Luke', '10:25'])
assert 'show-compassion' in samaritan and 'show-mercy' not in samaritan, 'The Samaritan\'s "mercy" is relief of suffering, coded as compassion'

weights = {}
for p in published['passages']:
    for c in codes(p):
        weights[c] = weights.get(c, 0) + 1
love_groups = {ch['group'] for n in dim['hierarchy'] if n['id'] == 'love' for ch in n['children']}
love_weight = sum(w for c, w in weights.items() if codes_T[c]['group'] in love_groups)
print(f"PASS: {len(manifest['edits'])} reviewed item edits, {len(manifest['realm_moves'])} realm moves, "
      f"{len(manifest['new_codes'])} new codes; compassion-space boundaries hold; "
      f"{len(used_world)} conduct teachings each in one place; Love & compassion = {love_weight} associations.")

# Reader release: exact evidence and changed pairs, not just aggregate numbers.
reader = json.loads((root / 'gospel-coding/taxonomy-reader-2026-11-26.json').read_text())
parser = argparse.ArgumentParser()
parser.add_argument('--baseline', type=Path, help='Pre-reader v3 data.json; check every change against the ledger')
args = parser.parse_args()
refs = {p['reference']: p for p in published['passages']}
before = json.loads(args.baseline.read_text()) if args.baseline else None
baseline = {p['reference']: p for p in before['passages']} if before else {}
for edit in reader['edits']:
    p = refs[edit['reference']]
    for action in ('remove', 'add'):
        if line := edit[action]:
            cid, mode, verses, statement = line[2:].split(' | ')
            item = dict(code=cid, mode=MODES[mode], evidence=parse_refs(verses,p['verses'],'reader'),text=statement)
            assert (item in p['teachings']) == (action == 'add'), (p['reference'],action,cid)
            if baseline:
                working = baseline[p['reference']]['teachings']
                if action == 'add': working.append(item)
                else: working.remove(item)
if baseline:
    assert refs.keys() == baseline.keys()
    for ref, p in refs.items():
        prev = baseline[ref]
        prev['coding']['line'] = p['coding']['line']  # added/deleted source lines shift subsequent addresses
        order = lambda x: sorted(x, key=lambda i: i['code'])
        assert {**prev, 'teachings':order(prev['teachings'])} == {**p,'teachings':order(p['teachings'])}, ref
    print('PASS: all passage/source records match the backup after exactly the ledger edits (line offsets excepted).')
for c, n in [('show-mercy',3),('spare-others',3),('restore-relationship',1),('feed-hungry',7),('show-compassion',9),
             ('give-to-poor',7),('riches-endanger',3),('avoid-drunkenness',2),('give-generously',1)]:
    assert weights[c] == n, (c,weights[c])
assert dim['evidence_contexts'] == reader['evidence_contexts']
assert set(ref for bucket in dim['evidence_contexts']['feed-hungry'].values() for ref in bucket) == {p['reference'] for p in refs.values() if 'feed-hungry' in codes(p)}
assert not {'avoid-drunkenness'} & codes(passages['Matthew','24:45'])
assert len(used_world) == 111 and love_weight == 83
