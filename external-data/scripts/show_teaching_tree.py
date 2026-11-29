#!/usr/bin/env python3
"""Print the published teaching tree with counts: family > category > teaching.

  show_teaching_tree.py               conduct (How to live) summary
  show_teaching_tree.py --realm god   God & faith summary
  show_teaching_tree.py --codes       also list each teaching with its count
  show_teaching_tree.py --family love also list passages for one family id
Reads gospel-explorer/data.json only. Associations = passage x teaching pairs;
passages = distinct source passages (a union, so it does not sum).
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--realm', default='world', choices=['world', 'god'])
ap.add_argument('--codes', action='store_true')
ap.add_argument('--family')
args = ap.parse_args()
data = json.loads((ROOT / 'gospel-explorer/data.json').read_text())
dim = data['dimensions']['teachings']
groups = {g['id']: g for g in dim['groups']}
codes = {c['id']: c for c in dim['codes']}
hits = defaultdict(list)
for p in data['passages']:
    for item in p['teachings']:
        hits[item['code']].append(p['reference'])
by_group = defaultdict(list)
for c in dim['codes']:
    by_group[c['group']].append(c['id'])
families, placed = [], set()
for node in dim['hierarchy']:
    gids = [ch['group'] for ch in node['children']]
    families.append((node['id'], node['label'], gids)); placed |= set(gids)
for gid, g in groups.items():
    if gid not in placed:
        families.append((gid, g['label'], [gid]))
rows = []
for fid, label, gids in families:
    if groups[gids[0]]['realm'] != args.realm:
        continue
    cs = [c for g in gids for c in by_group[g]]
    rows.append((sum(len(hits[c]) for c in cs), fid, label, gids, cs))
total = sum(r[0] for r in rows)
print(f"{'':52}{'teach':>6}{'assoc':>7}{'passg':>7}")
for n, fid, label, gids, cs in sorted(rows, reverse=True):
    print(f"{label + ' [' + fid + ']':52}{len(cs):6}{n:7}{len(set(r for c in cs for r in hits[c])):7}")
    for g in gids if len(gids) > 1 or args.codes else []:
        gc = by_group[g]
        if len(gids) > 1:
            print(f"  {groups[g]['label']:50}{len(gc):6}{sum(len(hits[c]) for c in gc):7}{len(set(r for c in gc for r in hits[c])):7}")
        if args.codes or args.family == fid:
            for c in sorted(gc, key=lambda c: -len(hits[c])):
                print(f"      {len(hits[c]):3}  {codes[c]['label']}")
                if args.family == fid:
                    print('           ' + '; '.join(hits[c]))
print(f"{'Total':52}{sum(len(r[4]) for r in rows):6}{total:7}")
