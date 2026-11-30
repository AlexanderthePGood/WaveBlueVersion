#!/usr/bin/env python3
"""May's Alexandrite colours, one vanilla colour at a time (Alexander, 2026-11-30).
Run on the VANILLA May palettes (restore them from upstream first).

  green (10, 11)     -> dark purple
  red   (12, 13)     -> lilac
  brown (7, 8 hair; 4 darkest skin shade) -> indigo
Everything else stays vanilla. May's front sprite has no free colour slot, so its
Poke Ball follows the red -> lilac swap.
"""
import sys
sys.path.insert(0, 'tools/alexandrite')
from dark_player_palettes import rd, wr, gba, mix

SWAPS = {
    10: (96, 52, 144), 11: (64, 30, 104),       # green -> dark purple
    12: (206, 170, 240), 13: (164, 124, 210),    # red -> lilac
    7: (96, 78, 176), 8: (48, 32, 100), 4: (62, 42, 122),   # brown -> indigo
}

def recolour(path, reflection=False):
    cols = rd(path)
    if cols[9] not in ((205, 205, 222), (238, 238, 255)):
        sys.exit('%s is not the vanilla palette; restore it first' % path)
    for s, c in SWAPS.items():
        cols[s] = gba(mix(c, 0.3) if reflection else c)
    wr(path, cols)

recolour('graphics/object_events/palettes/may.pal')
recolour('graphics/object_events/palettes/may_reflection.pal', reflection=True)
recolour('graphics/trainers/palettes/may.pal')
print('done')
