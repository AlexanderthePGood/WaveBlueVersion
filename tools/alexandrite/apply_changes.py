#!/usr/bin/env python3
"""Apply the Alexandrite design data to this pokeemerald-expansion tree.

Inputs:
  - docs/alexandrite/data/species_changes.csv  (master sheet "Changes" tab:
    types, base stats, evolutions, locked abilities)
  - an Emerald Legacy checkout (github.com/cRz-Shadows/Pokemon_Emerald_Legacy,
    pinned at LEGACY_COMMIT) for the baseline abilities, level-up learnsets
    and egg moves of the original 386.

Rewrites, for national dex #1-386 only:
  - src/data/pokemon/species_info/gen_{1,2,3}_families.h
      .baseHP .. .baseSpDefense, .types, .abilities, .evolutions
  - src/data/pokemon/level_up_learnsets/gen_9.h   (official Gen 9 sets; the
      retyped Pokemon get the 'Retyped Gen 9' proposals from the movepools workbook)
  - src/data/moves_info.h                         (agreed move fixes, 'Gen 9 Holes & Fixes')
  - src/data/pokemon/all_learnables.json, egg_moves.h  (per-Pokemon additions/removals from the
      movepools workbook tab 'Learnable Overrides'; all_learnables.json is the pool the TM/HM/tutor
      teachable learnsets are built from)
Egg moves stay expansion's modern ones (baseline switched from Legacy to Gen 9 on 2026-11-30).

The script is idempotent: run it on a clean tree, or re-run it after the
sheets change. Rows still pending review (docs/alexandrite/data/pending_*)
are NOT applied.

usage: apply_changes.py LEGACY_CHECKOUT
"""
import csv
import os
import re
import subprocess
import sys

LEGACY_COMMIT = '6465639'
ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
DATA = os.path.join(ROOT, 'docs', 'alexandrite', 'data')
SPECIES_FILES = ['src/data/pokemon/species_info/gen_%d_families.h' % g for g in (1, 2, 3)]
LEARNSET_FILE = 'src/data/pokemon/level_up_learnsets/gen_9.h'
EGG_FILE = 'src/data/pokemon/egg_moves.h'

STAT_FIELDS = [('baseHP', 'HP'), ('baseAttack', 'Attack'), ('baseDefense', 'Defense'),
               ('baseSpeed', 'Speed'), ('baseSpAttack', 'Special Attack'),
               ('baseSpDefense', 'Special Defense')]
MANAGED = {f for f, _ in STAT_FIELDS} | {'types', 'abilities', 'evolutions'}

# Legacy uses pret's names; these are the only ones expansion spells differently.
LEGACY_RENAMES = {'MOVE_SMELLING_SALT': 'MOVE_SMELLING_SALTS'}

warnings = []


def read(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        return f.read()


def write(path, text):
    with open(os.path.join(ROOT, path), 'w', encoding='utf-8') as f:
        f.write(text)


def const(name):
    """'King's Rock' -> 'KINGS_ROCK', 'Ho-Oh' -> 'HO_OH', 'Mr. Mime' -> 'MR_MIME'."""
    name = name.replace('♀', '_F').replace('♂', '_M').replace("'", '').replace('.', '')
    return re.sub(r'[^A-Za-z0-9]+', '_', name).strip('_').upper()


ITEM_NAMES = {'DeepSeaTooth': 'ITEM_DEEP_SEA_TOOTH', 'DeepSeaScale': 'ITEM_DEEP_SEA_SCALE'}


# --------------------------------------------------------------------------
# Sheet data

def load_sheet():
    with open(os.path.join(DATA, 'species_changes.csv'), encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    return {int(r['Pokedex Number']): r for r in rows}


def dex_to_species():
    text = read('include/constants/species.h')
    out = {}
    for name, num in re.findall(r'^\s+(SPECIES_\w+) = (\d+),', text, re.M):
        num = int(num)
        if 1 <= num <= 386 and num not in out:
            out[num] = name
    assert len(out) == 386, len(out)
    return out


# --------------------------------------------------------------------------
# Legacy data

def load_legacy(path):
    head = subprocess.run(['git', '-C', path, 'rev-parse', '--short=7', 'HEAD'],
                          capture_output=True, text=True).stdout.strip()
    if head != LEGACY_COMMIT:
        warnings.append('Legacy checkout is at %s, expected %s' % (head, LEGACY_COMMIT))

    def src(p):
        with open(os.path.join(path, p), encoding='utf-8') as f:
            return f.read()

    info = src('src/data/pokemon/species_info.h')
    abilities = {}
    for m in re.finditer(r'\[(SPECIES_\w+)\] =\s*\n    \{(.*?)\n    \},?\n', info, re.S):
        a = re.search(r'\.abilities\s*=\s*\{\s*(ABILITY_\w+)\s*,\s*(ABILITY_\w+)\s*\}', m.group(2))
        if a:
            abilities[m.group(1)] = [a.group(1), a.group(2)]

    ls_text = src('src/data/pokemon/level_up_learnsets.h')
    arrays = {}
    for m in re.finditer(r'static const u16 (s\w+LevelUpLearnset)\[\] = \{(.*?)\};', ls_text, re.S):
        arrays[m.group(1)] = [(int(l), mv) for l, mv in
                              re.findall(r'LEVEL_UP_MOVE\(\s*(\d+),\s*(MOVE_\w+)\)', m.group(2))]
    ptrs = dict(re.findall(r'\[(SPECIES_\w+)\]\s*=\s*(s\w+LevelUpLearnset)',
                           src('src/data/pokemon/level_up_learnset_pointers.h')))
    levelup = {sp: arrays[arr] for sp, arr in ptrs.items() if arr in arrays}

    egg = {}
    for m in re.finditer(r'egg_moves\((\w+),(.*?)\)', src('src/data/pokemon/egg_moves.h'), re.S):
        egg['SPECIES_' + m.group(1)] = re.findall(r'MOVE_\w+', m.group(2))
    return abilities, levelup, egg


def legacy_name(sp):
    """Expansion names the base form of Deoxys and Castform; pret does not."""
    return {'SPECIES_DEOXYS_NORMAL': 'SPECIES_DEOXYS',
            'SPECIES_CASTFORM_NORMAL': 'SPECIES_CASTFORM'}.get(sp, sp)


# --------------------------------------------------------------------------
# Block editing helpers

def find_block(lines, species):
    """Return (start, end) line indexes of '[SPECIES_X] =' ... '    },'."""
    for i, l in enumerate(lines):
        if re.match(r'\s*\[%s\]\s*=\s*$' % species, l):
            for j in range(i + 1, len(lines)):
                if lines[j].rstrip() == '    },':
                    return i, j
    return None


def stmt_field(line):
    m = re.match(r'\s*\.(\w+)\s*=', line)
    return m.group(1) if m else None


def stmt_end(lines, i):
    """Index of the last line of the designated-initializer statement at i."""
    bal = 0
    depth = 0
    j = i
    while True:
        s = lines[j].strip()
        if s.startswith('#if'):
            depth += 1
        elif s.startswith('#endif'):
            depth -= 1
            if depth == 0 and bal <= 0:
                return j
        elif not s.startswith('#'):
            bal += s.count('(') + s.count('{') - s.count(')') - s.count('}')
            if bal <= 0 and s.endswith(',') and depth == 0:
                return j
        j += 1


def strip_managed(body, species):
    """Remove every managed field from a block body, including #if groups that
    only switch between versions of managed fields."""
    out = []
    i = 0
    while i < len(body):
        s = body[i].strip()
        if s.startswith('#if'):
            # find matching #endif and collect fields inside
            depth, j = 0, i
            fields = set()
            while True:
                t = body[j].strip()
                if t.startswith('#if'):
                    depth += 1
                elif t.startswith('#endif'):
                    depth -= 1
                    if depth == 0:
                        break
                elif not t.startswith('#'):
                    f = stmt_field(body[j])
                    if f:
                        fields.add(f)
                j += 1
            if fields and fields <= MANAGED:
                i = j + 1
                continue
            if fields & MANAGED:
                raise SystemExit('%s: #if group mixes managed and unmanaged fields: %s'
                                 % (species, sorted(fields)))
            out.extend(body[i:j + 1])
            i = j + 1
            continue
        f = stmt_field(body[i])
        if f in MANAGED:
            i = stmt_end(body, i) + 1
            continue
        out.append(body[i])
        i += 1
    return out


# --------------------------------------------------------------------------
# Field builders

def types_line(row):
    t1, t2 = row['Type'], row['Type 2']
    if t2 == t1:
        t2 = ''
    if t2:
        return 'MON_TYPES(TYPE_%s, TYPE_%s)' % (const(t1), const(t2))
    return 'MON_TYPES(TYPE_%s)' % const(t1)


def evolutions(row, name_to_species, current):
    method = row['Evolves Into / Method'].strip()
    if method in ('', '—'):
        return None
    entries = []
    for part in method.split(';'):
        part = part.strip()
        if '—' not in part:
            continue  # e.g. "Shedinja also obtained"
        target, how = [p.strip() for p in part.split('—', 1)]
        lv = re.match(r'Lv\. (\d+)', how)
        if '/' in target:
            # Wurmple, Tyrogue: keep expansion's branch conditions, set the level.
            if not lv:
                raise SystemExit('unhandled split evolution: %s' % part)
            return re.sub(r'EVO_LEVEL, \d+', 'EVO_LEVEL, %s' % lv.group(1), current)
        sp = name_to_species[target]
        if lv:
            entries.append('{EVO_LEVEL, %s, %s}' % (lv.group(1), sp))
        else:
            item = ITEM_NAMES.get(how, 'ITEM_' + const(how))
            entries.append('{EVO_ITEM, %s, %s}' % (item, sp))
    if 'Shedinja also obtained' in method:
        # keep expansion's Shedinja split, just change Ninjask's level
        return re.sub(r'\{EVO_LEVEL, \d+, SPECIES_NINJASK\}', entries[0], current)
    pad = '\n' + ' ' * 32
    return 'EVOLUTION(' + (',' + pad).join(entries) + ')'


def current_field(body, field):
    for i, l in enumerate(body):
        if stmt_field(l) == field:
            end = stmt_end(body, i)
            text = '\n'.join(body[i:end + 1])
            return text.split('=', 1)[1].strip().rstrip(',')
    return None


# --------------------------------------------------------------------------

def patch_species(sheet, dex_sp, legacy_abilities):
    name_to_species = {r['Name']: dex_sp[d] for d, r in sheet.items()}
    found = set()
    for path in SPECIES_FILES:
        lines = read(path).split('\n')
        for dex, sp in dex_sp.items():
            loc = find_block(lines, sp)
            if not loc:
                continue
            found.add(dex)
            row = sheet[dex]
            start, end = loc
            body = lines[start + 2:end]  # between '{' and '},'
            evo_now = current_field(body, 'evolutions')
            body = strip_managed(body, sp)

            new = ['        .%-13s = %s,' % (f, int(float(row[col]))) for f, col in STAT_FIELDS]
            new.append('        .types = %s,' % types_line(row))
            abil = list(legacy_abilities[legacy_name(sp)])
            abil = ['ABILITY_SOUNDPROOF' if a == 'ABILITY_CACOPHONY' else a for a in abil]
            if abil[1] == abil[0]:
                abil[1] = 'ABILITY_NONE'  # Legacy lists Granbull as Intimidate/Intimidate
            if row['Ability 1'] or row['Ability 2']:
                abil = ['ABILITY_' + const(row['Ability 1']) if row['Ability 1'] else 'ABILITY_NONE',
                        'ABILITY_' + const(row['Ability 2']) if row['Ability 2'] else 'ABILITY_NONE']
            new.append('        .abilities = { %s, %s, ABILITY_NONE },' % tuple(abil))
            evo = evolutions(row, name_to_species, evo_now)
            if evo:
                new.append('        .evolutions = %s,' % evo)
            lines[start + 2:end] = new + body
        write(path, '\n'.join(lines))
    missing = set(dex_sp) - found
    for dex in sorted(missing):
        warnings.append('no species block for #%d %s (macro-built?)' % (dex, dex_sp[dex]))


def replace_array(text, name, ctype, items):
    pat = re.compile(r'(static const %s %s\[\] = \{)(.*?)(\n\};)' % (re.escape(ctype), name), re.S)
    if not pat.search(text):
        warnings.append('array %s not found' % name)
        return text
    return pat.sub(lambda m: m.group(1) + '\n' + '\n'.join(items) + m.group(3), text, count=1)


def patch_learnsets(dex_sp, legacy_levelup, legacy_egg):
    info = '\n'.join(read(p) for p in SPECIES_FILES)
    known_moves = set(re.findall(r'^\s+(MOVE_\w+)\s*[=,]', read('include/constants/moves.h'), re.M))

    def fix(mv):
        mv = LEGACY_RENAMES.get(mv, mv)
        if mv not in known_moves:
            raise SystemExit('unknown move %s' % mv)
        return mv

    ls_text = read(LEARNSET_FILE)
    egg_text = read(EGG_FILE)
    for dex, sp in dex_sp.items():
        loc = re.search(r'\[%s\]\s*=\s*\{(.*?)\n    \},' % sp, info, re.S)
        block = loc.group(1) if loc else ''
        lsname = re.search(r'\.levelUpLearnset = (s\w+)', block)
        eggname = re.search(r'\.eggMoveLearnset = (s\w+)', block)
        legacy_sp = legacy_name(sp)
        if lsname and legacy_sp in legacy_levelup:
            items = ['    LEVEL_UP_MOVE(%2d, %s),' % (lv, fix(mv)) for lv, mv in legacy_levelup[legacy_sp]]
            ls_text = replace_array(ls_text, lsname.group(1), 'struct LevelUpMove',
                                    items + ['    LEVEL_UP_END'])
        elif legacy_sp in legacy_levelup:
            warnings.append('%s: no expansion level-up array' % sp)
        if legacy_sp in legacy_egg:
            if eggname and eggname.group(1) != 'sNoneEggMoveLearnset':
                items = ['    %s,' % fix(mv) for mv in legacy_egg[legacy_sp]] + ['    MOVE_UNAVAILABLE,']
                egg_text = replace_array(egg_text, eggname.group(1), 'u16', items)
            else:
                warnings.append('%s: Legacy has egg moves but expansion has no array' % sp)
    write(LEARNSET_FILE, ls_text)
    write(EGG_FILE, egg_text)


def move_constants():
    text = read('src/data/moves_info.h')
    out = {}
    for m in re.finditer(r'\n    \[(MOVE_\w+)\] =\s*\{.*?\.name = (?:COMPOUND_STRING|HANDLE_EXPANDED_MOVE_NAME)\("([^"]*)"', text, re.S):
        out.setdefault(re.sub(r'[^A-Z0-9]', '', m.group(2).upper()), m.group(1))
    return out


def patch_retyped_learnsets(dex_sp):
    """Write the 'Retyped Gen 9' proposals (docs/alexandrite/data/retyped_gen9.csv) into gen_9.h."""
    names = move_constants()
    info = '\n'.join(read(p) for p in SPECIES_FILES)
    ls_text = read(LEARNSET_FILE)
    with open(os.path.join(DATA, 'retyped_gen9.csv'), encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    col = next(c for c in rows[0] if c.startswith('Proposed level-up'))
    for r in rows:
        sp = dex_sp.get(int(r['Dex']))
        loc = re.search(r'\[%s\]\s*=\s*\{(.*?)\n    \},' % sp, info, re.S)
        lsname = re.search(r'\.levelUpLearnset = (s\w+)', loc.group(1) if loc else '')
        if not lsname:
            warnings.append('%s: no level-up array' % sp)
            continue
        items = []
        for entry in r[col].split(', '):
            m = re.match(r'(Evo|\d+) (.+?)[~*!]?$', entry.strip())
            lvl = 0 if m.group(1) == 'Evo' else int(m.group(1))
            key = re.sub(r'[^A-Z0-9]', '', m.group(2).upper())
            if key not in names:
                raise SystemExit('%s: unknown move %r' % (sp, m.group(2)))
            items.append('    LEVEL_UP_MOVE(%2d, %s),' % (lvl, names[key]))
        ls_text = replace_array(ls_text, lsname.group(1), 'struct LevelUpMove', items + ['    LEVEL_UP_END'])
    write(LEARNSET_FILE, ls_text)


def patch_learnable_overrides(dex_sp):
    """Apply 'Learnable Overrides' (docs/alexandrite/data/learnable_overrides.csv).

    Teachable rows edit the species' list in all_learnables.json (TM/HM/tutor pool);
    egg rows edit the species' egg move array."""
    path = os.path.join(DATA, 'learnable_overrides.csv')
    if not os.path.exists(path):
        return
    import json
    names = move_constants()

    def moves(cell, sp):
        out = []
        for name in filter(None, (x.strip() for x in (cell or '').split(','))):
            key = re.sub(r'[^A-Z0-9]', '', name.upper())
            if key not in names:
                raise SystemExit('%s: unknown move %r' % (sp, name))
            out.append(names[key])
        return out

    with open(path, encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    lpath = 'src/data/pokemon/all_learnables.json'
    learnables = json.loads(read(lpath))
    info = '\n'.join(read(p) for p in SPECIES_FILES)
    egg_text = read(EGG_FILE)
    for r in rows:
        sp = dex_sp.get(int(r['Dex']))
        add, remove = moves(r['Add'], sp), moves(r['Remove'], sp)
        if r['Learnset'].startswith('Teachable'):
            key = sp[len('SPECIES_'):]
            cur = set(learnables[key]) - set(remove) | set(add)
            learnables[key] = sorted(cur)
        elif r['Learnset'].startswith('Egg'):
            loc = re.search(r'\[%s\]\s*=\s*\{(.*?)\n    \},' % sp, info, re.S)
            eggname = re.search(r'\.eggMoveLearnset = (s\w+)', loc.group(1)).group(1)
            m = re.search(r'%s\[\] = \{\n(.*?)\n    MOVE_UNAVAILABLE,' % eggname, egg_text, re.S)
            cur = re.findall(r'MOVE_\w+', m.group(1))
            cur = [mv for mv in cur if mv not in remove] + [mv for mv in add if mv not in cur]
            egg_text = replace_array(egg_text, eggname, 'u16',
                                     ['    %s,' % mv for mv in cur] + ['    MOVE_UNAVAILABLE,'])
        else:
            raise SystemExit('unknown Learnset %r' % r['Learnset'])
    write(lpath, json.dumps(learnables, indent=2))
    write(EGG_FILE, egg_text)


# Agreed in the movepools workbook, tab 'Gen 9 Holes & Fixes' (2026-11-30).
MOVE_FIXES = {
    'MOVE_FAIRY_WIND': {'power': 50, 'category': 'DAMAGE_CATEGORY_PHYSICAL'},
    'MOVE_FEINT_ATTACK': {'power': 50, 'category': 'DAMAGE_CATEGORY_SPECIAL'},
    'MOVE_ASTONISH': {'category': 'DAMAGE_CATEGORY_SPECIAL'},
    'MOVE_OMINOUS_WIND': {'power': 90},
    'MOVE_HEART_STAMP': {'power': 50, 'chance': 33},
    'MOVE_ANCIENT_POWER': {'power': 50, 'chance': 15},
    'MOVE_MIRROR_SHOT': {'power': 50, 'accuracy': 100, 'chance': 33},
}


def patch_moves():
    path = 'src/data/moves_info.h'
    text = read(path)
    for mv, fields in MOVE_FIXES.items():
        m = re.search(r'\n    \[%s\] =\s*\{.*?\n    \},' % mv, text, re.S)
        if not m:
            raise SystemExit('move %s not found' % mv)
        block = m.group(0)
        for k, v in fields.items():
            if k == 'chance':
                block, n = re.subn(r'(\.chance = )\d+', r'\g<1>%d' % v, block, count=1)
            elif k == 'accuracy':
                block, n = re.subn(r'(\n        \.accuracy = )[^,]+', r'\g<1>%d' % v, block, count=1)
            else:
                block, n = re.subn(r'(\.%s = )[^,]+' % k, r'\g<1>%s' % v, block, count=1)
            if n != 1:
                raise SystemExit('%s: field %s not found' % (mv, k))
        text = text[:m.start()] + block + text[m.end():]
    write(path, text)


def patch_type_chart():
    path = 'src/data/types_info.h'
    text = read(path)
    order = ['NONE', 'NORMAL', 'FIGHTING', 'FLYING', 'POISON', 'GROUND', 'ROCK', 'BUG', 'GHOST',
             'STEEL', 'MYSTERY', 'FIRE', 'WATER', 'GRASS', 'ELECTRIC', 'PSYCHIC', 'ICE', 'DRAGON',
             'DARK', 'FAIRY', 'STELLAR']
    with open(os.path.join(DATA, 'type_chart_changes.csv'), encoding='utf-8') as f:
        changes = list(csv.DictReader(f))
    for ch in changes:
        atk, dfn = const(ch['Attacking type']), const(ch['Defending type'])
        mult = ch['Alexandrite'].rstrip('x')
        m = re.search(r'(    \[TYPE_%s\]\s*= \{)([^}]*)(\},)' % atk, text)
        cells = [c.strip() for c in m.group(2).split(',')]
        cells[order.index(dfn)] = 'X(%s)' % (mult if '.' in mult else mult + '.0')
        text = text[:m.start(2)] + ', '.join(cells) + text[m.end(2):]
    write(path, text)


def patch_config():
    for path, key, val in [('include/config/pokemon.h', 'P_LVL_UP_LEARNSETS', 'GEN_9'),
                           ('include/config/item.h', 'I_USE_EVO_HELD_ITEMS_FROM_BAG', 'TRUE')]:
        text = read(path)
        text, n = re.subn(r'(#define %s\s+)\w+' % key, r'\g<1>%s' % val, text)
        assert n == 1, key
        write(path, text)


def main():
    legacy = sys.argv[1]
    sheet = load_sheet()
    dex_sp = dex_to_species()
    abilities, levelup, egg = load_legacy(legacy)
    patch_species(sheet, dex_sp, abilities)
    patch_retyped_learnsets(dex_sp)
    patch_learnable_overrides(dex_sp)
    patch_moves()
    patch_type_chart()
    patch_config()
    for w in warnings:
        print('warning:', w)


if __name__ == '__main__':
    main()
