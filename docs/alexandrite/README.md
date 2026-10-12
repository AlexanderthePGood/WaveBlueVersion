# Pokémon Alexandrite

Alexandrite is built on [pokeemerald-expansion](https://github.com/rh-hideout/pokeemerald-expansion)
(upstream commit `7b4344c7`, version 1.17.2 dev). Expansion already provides the Fairy type, the
physical/special split and every later-gen ability, so none of that needs porting.

[Emerald Legacy](https://github.com/cRz-Shadows/Pokemon_Emerald_Legacy) (commit `6465639`) is built
on vanilla pret/pokeemerald and deliberately has no Fairy type or split, so its changes are ported
*into* this tree rather than the other way round.

## Where the design data lives

The design workbooks are the source of truth. `tools/alexandrite/export_sheets.py` snapshots them
into `docs/alexandrite/data/`, and `tools/alexandrite/apply_changes.py` writes those snapshots into
the game data. To pick up sheet edits:

```sh
python3 tools/alexandrite/export_sheets.py Pokemon_Alexandrite_Master_Sheet_Clean.xlsx Alexandrite_Movepools.xlsx
git checkout -- src include          # start from the unpatched files
python3 tools/alexandrite/apply_changes.py path/to/Pokemon_Emerald_Legacy
make -j$(nproc)
```

## What is applied (national dex #1-386)

| Data | Source | Files |
|---|---|---|
| Types and base stats | Master sheet, Changes tab | `src/data/pokemon/species_info/gen_{1,2,3}_families.h` |
| Evolutions (levels, trade evos as items) | Master sheet, Changes tab | same |
| Abilities | Emerald Legacy, overridden by the 4 locked in the sheet (Espeon, Medicham, Dewgong, Persian) | same |
| Level-up learnsets | Emerald Legacy | `src/data/pokemon/level_up_learnsets/gen_3.h` |
| Egg moves | Emerald Legacy | `src/data/pokemon/egg_moves.h` |
| Type chart: Bug hits Fairy 2x, Bug resists Bug | Master sheet, Type Chart Changes tab | `src/data/types_info.h` |

Config changes:
- `P_LVL_UP_LEARNSETS` = `GEN_3`, so the Legacy learnsets are the ones compiled in.
- `I_USE_EVO_HELD_ITEMS_FROM_BAG` = `TRUE`, so Metal Coat, King's Rock, Upgrade and the DeepSea items
  evolve like stones (the sheet's replacement for trade evolutions).

Notes:
- Abilities have two slots, as in the sheet; the hidden-ability slot is empty.
- Evolutions to Gen IV+ Pokémon (e.g. Electivire, Leafeon) are removed, since the roster is the original 386.
- Legacy's Cacophony (an unused Gen III placeholder) is mapped to Soundproof; Granbull's duplicate
  Intimidate is collapsed to one slot.

## Pending review (not applied)

- `data/pending_retyped_learnsets.csv`: proposed level-up learnsets and abilities for the 84 retyped Pokémon.
- `data/pending_fairy_tms.csv`: proposed Fairy TMs. The TM/tutor list is still expansion's default
  (the Gen III TMs, with modern compatibility) until the TM review is done.

## Not yet ported from Emerald Legacy

Trainers and rematches, wild encounters, map and script changes, item placements, story changes
and other QoL. These touch maps and scripts rather than species data, so they're ported by hand.
