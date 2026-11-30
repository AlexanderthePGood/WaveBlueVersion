#!/usr/bin/env python3
"""Port Emerald Legacy's trainers into this expansion tree's src/data/trainers.party.

usage: port_legacy_trainers.py LEGACY_CHECKOUT
Run from the repo root after apply_changes.py (abilities are resolved from the
patched species data). Existing trainer ids are replaced; Legacy-only trainers (ids added to
include/constants/opponents.h) are appended. Report: docs/alexandrite/legacy_trainers_port.md.
Pokemon without explicit Legacy moves get the game's default moveset, which now
comes from the Gen 9 / Alexandrite learnsets.
"""
import os, re, sys
L = sys.argv[1]
RENAMED = {'TRAINER_WALLACE_1': 'TRAINER_WALLACE', 'TRAINER_BRENDAN': 'TRAINER_BRENDEN', 'TRAINER_STEVEN_1': 'TRAINER_STEVEN'}  # Legacy -> expansion ids
MOVE_RENAMES = {'MOVE_SMELLING_SALT': 'MOVE_SMELLING_SALTS', 'MOVE_FAINT_ATTACK': 'MOVE_FEINT_ATTACK', 'MOVE_HI_JUMP_KICK': 'MOVE_HIGH_JUMP_KICK', 'MOVE_VICE_GRIP': 'MOVE_VISE_GRIP'}
AI = {'AI_SCRIPT_CHECK_BAD_MOVE': 'Check Bad Move', 'AI_SCRIPT_TRY_TO_FAINT': 'Try To Faint', 'AI_SCRIPT_CHECK_VIABILITY': 'Check Viability',
      'AI_SCRIPT_SETUP_FIRST_TURN': 'Force Setup First Turn', 'AI_SCRIPT_RISKY': 'Risky', 'AI_SCRIPT_PREFER_BATON_PASS': 'Prefer Baton Pass',
      'AI_SCRIPT_HP_AWARE': 'HP Aware', 'AI_SCRIPT_PREFER_POWER_EXTREMES': 'Try To 2HKO'}
# Legacy-only trainer classes; mapped to the closest existing class until new classes are added.
CLASS_FALLBACK = {'TRAINER_CLASS_WALLY': 'TRAINER_CLASS_RIVAL', 'TRAINER_CLASS_CHAMPION_STEVEN': 'TRAINER_CLASS_CHAMPION'}  # LOREKEEPER is added to trainers.h
FEMALE = {'TRAINER_ZINNIA', 'TRAINER_COURTNEY_1', 'TRAINER_COURTNEY_2'}  # Legacy leaves these unflagged
STATS = ['HP', 'Atk', 'Def', 'Spe', 'SpA', 'SpD']  # pret order


def read(p):
    t = open(p, encoding='utf-8', errors='replace').read()
    t = re.sub(r'/\*.*?\*/', '', t, flags=re.S)
    return re.sub(r'//[^\n]*', '', t)


def defines_raw(p):
    return dict(re.findall(r'#define (\w+)\s+(\{[^}]*\}|\w+)', read(p)))

PK = defines_raw(L + '/include/constants/pokemon.h')
def resolve(v):
    seen = 0
    while v in PK and seen < 5: v = PK[v]; seen += 1
    return v


def trainers(path):
    out = {}
    for m in re.finditer(r'\[(TRAINER_\w+)\]\s*=\s*\{(.*?)\n    \},', read(path), re.S):
        out[m.group(1)] = dict((f.group(1), f.group(2).strip()) for f in re.finditer(r'\.(\w+)\s*=\s*(.*?),\s*\n', m.group(2) + '\n'))
    return out


def parties(path):
    txt = read(path); out = {}
    for m in re.finditer(r'static const struct TrainerMon\w*\s+(\w+)\[\]\s*=\s*\{', txt):
        i, depth, bodies, cur = m.end(), 1, [], None
        while depth:
            ch = txt[i]
            if ch == '{':
                depth += 1
                if depth == 2: cur = i + 1
            elif ch == '}':
                if depth == 2: bodies.append(txt[cur:i])
                depth -= 1
            i += 1
        out[m.group(1)] = [dict((f.group(1), f.group(2).strip()) for f in re.finditer(r'\.(\w+)(?:\[\w*\])?\s*=\s*(\{[^}]*\}|_\("[^"]*"\)|[^,\n]+)', b)) for b in bodies]
    return out


def title(const, prefix):
    s = const[len(prefix):] if const.startswith(prefix) else const
    return ' '.join(w.capitalize() for w in s.split('_'))


def abilities_by_species():
    out = {}
    for g in range(1, 10):
        p = 'src/data/pokemon/species_info/gen_%d_families.h' % g
        if not os.path.exists(p): continue
        for m in re.finditer(r'\[(SPECIES_\w+)\]\s*=\s*\{(.*?)\n    \},', read(p), re.S):
            a = re.search(r'\.abilities = \{([^}]*)\}', m.group(2))
            if a: out[m.group(1)] = [x.strip() for x in a.group(1).split(',')]
    return out


def main():
    T = trainers(L + '/src/data/trainers.h'); P = parties(L + '/src/data/trainer_parties.h')
    abil = abilities_by_species()
    party_path = 'src/data/trainers.party'
    text = open(party_path, encoding='utf-8').read()
    blocks = re.split(r'(?m)^(?==== TRAINER_)', text)
    head, blocks = blocks[0], blocks[1:]
    idx = {re.match(r'=== (TRAINER_\w+) ===', b).group(1): i for i, b in enumerate(blocks)}
    ported, missing, notes = 0, [], []
    for tid, t in T.items():
        if tid == 'TRAINER_NONE': continue
        eid = RENAMED.get(tid, tid)
        if eid not in idx:  # Legacy-only trainer: its id is added to opponents.h, append a new block
            missing.append(tid); blocks.append(''); idx[eid] = len(blocks) - 1
        old = blocks[idx[eid]]
        if not old:  # new Elite Four / Wallace rematch ids reuse the original's mugshot
            base = re.sub(r'_2(_SINGLE)?$', '', eid)
            if base in idx: old = ''.join(l + '\n' for l in blocks[idx[base]].split('\n') if l.startswith('Mugshot:'))
        keep = dict(re.findall(r'(?m)^(Gender|Music|Mugshot|Starting Status|Battle Type): (.*)$', old))
        party = P.get(re.search(r'TRAINER_MON\((\w+)\)', t.get('party', '')).group(1), []) if 'TRAINER_MON' in t.get('party', '') else []
        name = re.search(r'_\("(.*)"\)', t.get('trainerName', '_("")')).group(1)
        lines = ['=== %s ===' % eid, 'Name: %s' % name, 'Class: %s' % title(CLASS_FALLBACK.get(t['trainerClass'], t['trainerClass']), 'TRAINER_CLASS_'), 'Pic: %s' % title(t['trainerPic'], 'TRAINER_PIC_')]
        mus = t.get('encounterMusic_gender', '')
        lines.append('Gender: %s' % ('Female' if 'F_TRAINER_FEMALE' in mus or eid in FEMALE else keep.get('Gender', 'Male')))
        mm = re.search(r'TRAINER_ENCOUNTER_MUSIC_\w+', mus)
        lines.append('Music: %s' % (title(mm.group(0), 'TRAINER_ENCOUNTER_MUSIC_') if mm else keep.get('Music', 'Male')))
        items = [x.strip() for x in t.get('items', '{}').strip('{}').split(',') if x.strip() and x.strip() != 'ITEM_NONE']
        if items: lines.append('Items: %s' % ' / '.join(items))
        lines.append('Double Battle: %s' % ('Yes' if t.get('doubleBattle') == 'TRUE' else 'No'))
        ai = [AI[f.strip()] for f in t.get('aiFlags', '0').split('|') if f.strip() in AI]
        if ai: lines.append('AI: %s' % ' / '.join(ai))
        if 'Mugshot' in keep: lines.append('Mugshot: %s' % keep['Mugshot'])
        lines.append('')
        for mon in party:
            sp = mon['species']
            nick = re.search(r'_\("(.*)"\)', mon.get('nickname', '')) if 'nickname' in mon else None
            first = ('%s (%s)' % (nick.group(1), sp)) if nick and nick.group(1) else sp
            if mon.get('heldItem', 'ITEM_NONE') not in ('ITEM_NONE', '0'): first += ' @ %s' % mon['heldItem']
            ml = [first, 'Level: %s' % mon['lvl']]
            if 'ivs' in mon:
                v = re.findall(r'\d+', resolve(mon['ivs']))
                ivs = [int(x) for x in v] if len(v) == 6 else [31] * 6
            else:
                iv = int(mon.get('iv', '0')) if mon.get('iv', '0').isdigit() else 0
                ivs = [iv * 31 // 255] * 6
            if 'ability' in mon:
                slot = {'ABILITY_SLOT_1': 0, 'ABILITY_SLOT_2': 1, 'ABILITY_HIDDEN': 2}.get(mon['ability'])
                a = abil.get(sp, [])
                if slot is not None and slot < len(a) and a[slot] not in ('ABILITY_NONE', ''):
                    ml.append('Ability: %s' % a[slot])
            ml.append('IVs: ' + ' / '.join('%d %s' % (ivs[i], STATS[i]) for i in range(6)))
            if 'evs' in mon:
                ev = [int(x) for x in re.findall(r'\d+', resolve(mon['evs']))]
                if len(ev) == 6 and any(ev): ml.append('EVs: ' + ' / '.join('%d %s' % (ev[i], STATS[i]) for i in range(6) if ev[i]))
            if 'moves' in mon:
                for mvn in re.findall(r'MOVE_\w+', mon['moves']):
                    if mvn != 'MOVE_NONE': ml.append('- %s' % MOVE_RENAMES.get(mvn, mvn))
            lines += ml + ['']
        blocks[idx[eid]] = '\n'.join(lines) + '\n'
        ported += 1
    open(party_path, 'w', encoding='utf-8').write(head + ''.join(blocks))
    os.makedirs('docs/alexandrite', exist_ok=True)
    with open('docs/alexandrite/legacy_trainers_port.md', 'w') as f:
        f.write('# Emerald Legacy trainer port\n\nPorted %d trainers into src/data/trainers.party.\n\nLegacy-only trainers added as new ids (%d): %s\n' % (ported, len(missing), ', '.join(missing) or 'none'))
    print('ported', ported, 'missing', len(missing))


if __name__ == '__main__':
    main()
