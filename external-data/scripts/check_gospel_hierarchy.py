#!/usr/bin/env python3
"""Validate the teaching navigation tree; optional --baseline compares all content."""
import argparse
import copy
import json
from pathlib import Path
from gospel_coding import CodingError, load_coding, load_teaching_hierarchy

root = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--baseline', type=Path)
args = parser.parse_args()
source, codebook, passages, warnings = load_coding(require_complete=True)
data = json.loads((root / 'gospel-explorer/data.json').read_text())
config = json.loads((root / 'gospel-coding/teaching-hierarchy.json').read_text())
assert data['dimensions']['teachings']['hierarchy'] == load_teaching_hierarchy(codebook)
families = {n['id']: [c['group'] for c in n['children']] for n in config['nodes']}
assert families == {
    'love': ['neighbor', 'help', 'welcome', 'protect'],
    'peace': ['harm','repair'], 'justice': ['property','fairness'],
    'integrity': ['speech','trust'], 'humility': ['service','contempt'],
    'wisdom': ['priorities','discernment'],
}, families
world = {gid for gid, g in codebook.groups['T'].items() if g['realm'] == 'world'}
unlisted_world = world - {g for gs in families.values() for g in gs}
assert unlisted_world == {'family', 'money', 'character'}, unlisted_world
bad_configs = []
bad = copy.deepcopy(config); bad['nodes'][0]['children'].append(copy.deepcopy(bad['nodes'][0]['children'][0])); bad_configs.append(bad)
bad = copy.deepcopy(config); bad['nodes'][0]['children'][0]['group'] = 'nonexistent'; bad_configs.append(bad)
bad = copy.deepcopy(config); bad['nodes'][0]['children'][0]['group'] = 'faith'; bad_configs.append(bad)
bad = copy.deepcopy(config); bad['nodes'][0]['children'] = []; bad_configs.append(bad)
bad = copy.deepcopy(config); bad['nodes'][0]['id'] = 'family'; bad_configs.append(bad)
bad = copy.deepcopy(config); bad['nodes'][1]['children'].append({'id': 'x', 'label': 'X', 'group': 'help'}); bad_configs.append(bad)
for bad in bad_configs:
    try:
        load_teaching_hierarchy(codebook, bad)
    except CodingError:
        pass
    else:
        raise AssertionError(f'Invalid hierarchy accepted: {bad}')
if args.baseline:
    before = json.loads(args.baseline.read_text())
    assert before['passages'] == data['passages'], 'Passage assignments, evidence or source content changed'
    for dim in data['dimensions']:
        for field in ('groups', 'codes'):
            assert before['dimensions'][dim][field] == data['dimensions'][dim][field], (dim, field)
    print('PASS: baseline equality for every passage, code definition and original group; only navigation/metadata changed.')
print(f"PASS: {len(families)} conduct families with sub-categories plus 3 single-category families; duplicate, missing, mixed-realm, empty, colliding and twice-placed nodes rejected.")
