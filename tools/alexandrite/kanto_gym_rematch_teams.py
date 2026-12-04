#!/usr/bin/env python3
"""Alexandrite FireRed: Kanto gym leader rematch teams (TRAINER_LEADER_<X>_2.._5).

Writes/refreshes the rematch parties in src/data/trainers_frlg.party from TEAMS below, in the
format of Emerald Legacy's rematch parties: 1st rematch IVs 18 and no held items; postgame tiers
IVs 31 with held items. Moves are left to the species' level-up learnset for now.
Run from the repo root:  python3 tools/alexandrite/kanto_gym_rematch_teams.py
"""
import re

PARTY = 'src/data/trainers_frlg.party'
# trainerproc has no comments, so the generated blocks are found by their names.
BLOCK_RE = re.compile(r'\n=== TRAINER_LEADER_(?:BROCK|MISTY|LT_SURGE|ERIKA|KOGA|SABRINA|BLAINE|GIOVANNI)_[2-5] ===\n.*?(?=\n=== |\Z)', re.S)

# Ace (last mon) item, type item for the rest.
ITEMS = {
    'BROCK': ('ITEM_LEFTOVERS', 'ITEM_HARD_STONE'),
    'MISTY': ('ITEM_LEFTOVERS', 'ITEM_MYSTIC_WATER'),
    'LT_SURGE': ('ITEM_LEFTOVERS', 'ITEM_MAGNET'),
    'ERIKA': ('ITEM_LEFTOVERS', 'ITEM_MIRACLE_SEED'),
    'KOGA': ('ITEM_LEFTOVERS', 'ITEM_POISON_BARB'),
    'SABRINA': ('ITEM_LEFTOVERS', 'ITEM_TWISTED_SPOON'),
    'BLAINE': ('ITEM_LEFTOVERS', 'ITEM_CHARCOAL'),
    'GIOVANNI': ('ITEM_LEFTOVERS', 'ITEM_SOFT_SAND'),
}

# tier -> list of (species, level); levels for tiers 3-5 are the tier level.
TEAMS = {
    'BROCK': {
        2: [('OMANYTE', 24), ('KABUTO', 24), ('GRAVELER', 25), ('STEELIX', 25)],
        3: ['RHYDON', 'OMASTAR', 'KABUTOPS', 'AERODACTYL', 'STEELIX'],
        4: ['TYRANITAR', 'RHYDON', 'KABUTOPS', 'OMASTAR', 'AERODACTYL', 'STEELIX'],
        5: ['TYRANITAR', 'AERODACTYL', 'OMASTAR', 'ARMALDO', 'CRADILY', 'STEELIX'],
    },
    'MISTY': {
        2: [('TENTACOOL', 29), ('AZUMARILL', 29), ('VAPOREON', 29), ('STARMIE', 30)],
        3: ['LAPRAS', 'GOLDUCK', 'KINGDRA', 'AZUMARILL', 'STARMIE'],
        4: ['LAPRAS', 'GYARADOS', 'MILOTIC', 'KINGDRA', 'VAPOREON', 'STARMIE'],
        5: ['GYARADOS', 'MILOTIC', 'LAPRAS', 'KINGDRA', 'POLITOED', 'STARMIE'],
    },
    'LT_SURGE': {
        2: [('ELECTRODE', 44), ('MAGNETON', 44), ('ELECTABUZZ', 43), ('JOLTEON', 43), ('RAICHU', 45)],
        3: ['ELECTRODE', 'MAGNETON', 'AMPHAROS', 'ELECTABUZZ', 'RAICHU'],
        4: ['JOLTEON', 'MAGNETON', 'LANTURN', 'MANECTRIC', 'ELECTABUZZ', 'RAICHU'],
        5: ['AMPHAROS', 'JOLTEON', 'MAGNETON', 'ELECTRODE', 'MANECTRIC', 'RAICHU'],
    },
    'ERIKA': {
        2: [('JUMPLUFF', 44), ('TANGELA', 43), ('VICTREEBEL', 44), ('BELLOSSOM', 43), ('VILEPLUME', 45)],
        3: ['BELLOSSOM', 'JUMPLUFF', 'EXEGGUTOR', 'VICTREEBEL', 'TANGELA', 'VILEPLUME'],
        4: ['MEGANIUM', 'EXEGGUTOR', 'BRELOOM', 'JUMPLUFF', 'BELLOSSOM', 'VILEPLUME'],
        5: ['VENUSAUR', 'SCEPTILE', 'LUDICOLO', 'JUMPLUFF', 'BELLOSSOM', 'VILEPLUME'],
    },
    'KOGA': {
        2: [(s, 53) for s in ['ARIADOS', 'VENOMOTH', 'MUK', 'CROBAT', 'GENGAR', 'WEEZING']],
        3: ['ARIADOS', 'VENOMOTH', 'MUK', 'CROBAT', 'TENTACRUEL', 'WEEZING'],
        4: ['CROBAT', 'GENGAR', 'NIDOKING', 'SEVIPER', 'MUK', 'WEEZING'],
        5: ['GENGAR', 'CROBAT', 'NIDOKING', 'TENTACRUEL', 'SEVIPER', 'WEEZING'],
    },
    'SABRINA': {
        2: [(s, 53) for s in ['MR_MIME', 'HYPNO', 'SLOWBRO', 'ESPEON', 'GARDEVOIR', 'ALAKAZAM']],
        3: ['MR_MIME', 'SLOWBRO', 'ESPEON', 'HYPNO', 'GARDEVOIR', 'ALAKAZAM'],
        4: ['METAGROSS', 'SLOWKING', 'XATU', 'ESPEON', 'GARDEVOIR', 'ALAKAZAM'],
        5: ['METAGROSS', 'ESPEON', 'GARDEVOIR', 'JYNX', 'MR_MIME', 'ALAKAZAM'],
    },
    'BLAINE': {
        2: [(s, 53) for s in ['NINETALES', 'RAPIDASH', 'MAGMAR', 'HOUNDOOM', 'MAGCARGO', 'ARCANINE']],
        3: ['NINETALES', 'RAPIDASH', 'MAGMAR', 'FLAREON', 'HOUNDOOM', 'ARCANINE'],
        4: ['CHARIZARD', 'TYPHLOSION', 'HOUNDOOM', 'CAMERUPT', 'MAGMAR', 'ARCANINE'],
        5: ['CHARIZARD', 'TYPHLOSION', 'BLAZIKEN', 'NINETALES', 'RAPIDASH', 'ARCANINE'],
    },
    'GIOVANNI': {
        # No 1st rematch (as Juan in Legacy); this team is never reachable but fills the slot.
        2: [(s, 53) for s in ['DUGTRIO', 'NIDOQUEEN', 'NIDOKING', 'MAROWAK', 'PERSIAN', 'RHYDON']],
        3: ['DUGTRIO', 'NIDOQUEEN', 'NIDOKING', 'MAROWAK', 'PERSIAN', 'RHYDON'],
        4: ['NIDOKING', 'NIDOQUEEN', 'STEELIX', 'DONPHAN', 'MAROWAK', 'RHYDON'],
        5: ['STEELIX', 'AGGRON', 'NIDOKING', 'NIDOQUEEN', 'DUGTRIO', 'RHYDON'],
    },
}
TIER_LEVEL = {3: 60, 4: 65, 5: 70}


def header_of(text, leader):
    m = re.search(r'=== TRAINER_LEADER_%s ===\n(.*?)\n\n' % leader, text, re.S)
    lines = [l for l in m.group(1).split('\n') if not l.startswith(('Items:', 'Double Battle:', 'AI:'))]
    return '\n'.join(lines)


def build(text):
    out = ['']
    for leader, tiers in TEAMS.items():
        head = header_of(text, leader)
        ace_item, type_item = ITEMS[leader]
        for tier in range(2, 6):
            out.append('=== TRAINER_LEADER_%s_%d ===' % (leader, tier))
            out.append(head)
            out.append('Double Battle: Yes')
            out.append('AI: Check Bad Move / Try To Faint / Check Viability')
            out.append('')
            mons = tiers[tier]
            if tier != 2:
                mons = [(s, TIER_LEVEL[tier]) for s in mons]
            for i, (sp, lv) in enumerate(mons):
                if tier == 2:
                    out.append('SPECIES_%s' % sp)
                    out.append('Level: %d' % lv)
                    out.append('IVs: 18 HP / 18 Atk / 18 Def / 18 SpA / 18 SpD / 18 Spe')
                else:
                    item = ace_item if i == len(mons) - 1 else type_item
                    out.append('SPECIES_%s @ %s' % (sp, item))
                    out.append('Level: %d' % lv)
                    out.append('IVs: 31 HP / 31 Atk / 31 Def / 31 SpA / 31 SpD / 31 Spe')
                out.append('')
    return '\n'.join(out)


if __name__ == '__main__':
    text = open(PARTY).read()
    text = BLOCK_RE.sub('', text)
    text = text.rstrip('\n') + '\n' + build(text)
    open(PARTY, 'w').write(text)
    print('wrote', sum(4 for _ in TEAMS), 'rematch parties')
