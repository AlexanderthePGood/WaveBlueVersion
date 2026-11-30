#!/usr/bin/env python3
"""May's Alexandrite colours, one vanilla colour at a time (Alexander, 2026-11-30).
Run on the VANILLA May palettes (restore them from upstream first).

  green (10, 11)     -> lilac
  red   (12, 13)     -> dark purple (torso)
Everything else stays vanilla (hair stays brown). The front battle sprite gets its own
palette: pure white (14, 20 px) merges into the near-white (9) and slot 14 becomes a
red used only by the Poke Ball and her mouth.
"""
import sys
sys.path.insert(0, 'tools/alexandrite')
from dark_player_palettes import rd, wr, gba, mix

SWAPS = {
    10: (206, 170, 240), 11: (164, 124, 210),    # green -> lilac
    12: (96, 52, 144), 13: (64, 30, 104),        # red (torso) -> dark purple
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

from PIL import Image
cols = rd('graphics/trainers/palettes/may.pal')
cols[14] = gba((232, 80, 72))
wr('graphics/trainers/palettes/may_front.pal', cols)
FRONT = 'graphics/trainers/front_pics/may.png'
im = Image.open(FRONT); px = im.load()
for y in range(64):
    for x in range(64):
        v = px[x, y]
        if v == 14:
            px[x, y] = 9                                    # white -> near-white
        elif v in (12, 13) and (x <= 16 and 26 <= y <= 31 or 26 <= x <= 29 and 21 <= y <= 22):
            px[x, y] = 14                                   # Poke Ball and mouth stay red
im.save(FRONT)
print('done')
