#!/usr/bin/env python3
"""Port Emerald Legacy's wild encounters into src/data/wild_encounters.json.

usage: port_legacy_wild.py LEGACY_CHECKOUT   (run from the repo root)
Every map Legacy defines uses Legacy's entries, in Legacy's order; expansion's FRLG
entries are kept after them. Battle Pyramid and Battle
Pike tables are replaced by Legacy's.
"""
import json, sys
L = sys.argv[1]
leg = json.load(open(L + '/src/data/wild_encounters.json'))
path = 'src/data/wild_encounters.json'
exp = json.load(open(path))
lg = {g['label']: g for g in leg['wild_encounter_groups']}
replaced = added = 0
for g in exp['wild_encounter_groups']:
    if g['label'] not in lg:
        continue
    src = lg[g['label']]
    if g['label'] != 'gWildMonHeaders':
        g['encounters'] = src['encounters']; continue
    # Legacy keeps alternate sets (gRoute101_2, ...) right after the base entry and picks
    # them with VAR_<MAP>_WILD_SET offsets, so keep Legacy's order and append the
    # expansion-only (FRLG) entries after it.
    legacy_maps = {e['map'] for e in src['encounters']}
    rest = [e for e in g['encounters'] if e['map'] not in legacy_maps]
    replaced = len(g['encounters']) - len(rest); added = len(src['encounters']) - replaced
    g['encounters'] = src['encounters'] + rest
json.dump(exp, open(path, 'w'), indent=2)
open(path, 'a').write('\n')
print('replaced', replaced, 'added', added)
