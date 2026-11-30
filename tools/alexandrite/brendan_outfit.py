#!/usr/bin/env python3
"""Brendan's Alexandrite colours, one vanilla colour at a time (Alexander, 2026-11-30).
Run on the VANILLA Brendan palettes/front sprite (restore them from upstream first).

  green (10, 11) -> dark purple
  red   (12, 13) -> lilac
  brown (4)      -> indigo   (slot 4 is also the darkest skin shade / outline)
Everything else stays vanilla. The front battle sprite keeps a red Poke Ball via
its own palette (free slot 7).
"""
import sys
sys.path.insert(0, 'tools/alexandrite')
from PIL import Image
from dark_player_palettes import rd, wr, gba, mix

SWAPS = {
    10: (96, 52, 144), 11: (64, 30, 104),     # green -> dark purple
    12: (206, 170, 240), 13: (164, 124, 210),  # red -> lilac
    4: (62, 42, 122),                          # brown -> indigo
}
RED = (255, 98, 90)

def recolour(path, reflection=False):
    cols = rd(path)
    if cols[9] not in ((222, 230, 238), (238, 238, 255)):
        sys.exit('%s is not the vanilla palette; restore it first' % path)
    for s, c in SWAPS.items():
        cols[s] = gba(mix(c, 0.3) if reflection else c)
    wr(path, cols)
    return cols

recolour('graphics/object_events/palettes/brendan.pal')
recolour('graphics/object_events/palettes/brendan_reflection.pal', reflection=True)
cols = recolour('graphics/trainers/palettes/brendan.pal')
cols[7] = gba(RED)
wr('graphics/trainers/palettes/brendan_front.pal', cols)

FRONT = 'graphics/trainers/front_pics/brendan.png'
im = Image.open(FRONT); px = im.load()
for x, y in [(45, 29), (46, 29), (45, 30), (46, 30), (47, 30)]:
    px[x, y] = 7                                   # red Poke Ball
im.save(FRONT)
print('done')
