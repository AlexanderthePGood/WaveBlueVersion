#!/usr/bin/env python3
"""Brendan's Alexandrite outfit, applied to the VANILLA sprite and palettes
(restore them from upstream first; the script refuses to run twice).

Palette-only, keeping vanilla shading:
  white hat (9, 14)        -> dark purple (a step lighter than the shirt)
  navy shirt/trousers (5-8) -> dark purple
  green band/bag (10, 11)  -> purple
  red accents (12, 13)     -> brown (shoes, gloves, shirt panel)
Front battle sprite (own palette): trousers re-indexed onto the purple slots,
eye whites onto the lightest skin colour, and a red Poke Ball in free slot 7.
"""
import sys
sys.path.insert(0, 'tools/alexandrite')
from PIL import Image
from dark_player_palettes import rd, wr, gba, mix

HAT = {14: (104, 70, 150), 9: (84, 52, 128)}
SHIRT = {5: (88, 54, 130), 6: (68, 38, 108), 7: (52, 26, 88), 8: (38, 16, 68)}
PURPLE = {10: (150, 104, 206), 11: (112, 70, 168)}
BROWN = {12: (156, 102, 60), 13: (108, 66, 38)}
OUTFIT = {**HAT, **SHIRT, **PURPLE, **BROWN}
RED = (255, 98, 90)

def recolour(path, reflection=False):
    cols = rd(path)
    if cols[9] != (222, 230, 238) and cols[9] != (238, 238, 255):
        sys.exit('%s is not the vanilla palette; restore it first' % path)
    for s, c in OUTFIT.items():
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
for y in range(64):
    for x in range(64):
        v = px[x, y]
        if 38 <= y <= 50 and v in (5, 6, 7, 8):
            px[x, y] = 10 if v == 5 else 11            # trousers -> purple
        elif 18 <= y <= 19 and v in (9, 14):
            px[x, y] = 1                               # eye whites stay light
for x, y in [(45, 29), (46, 29), (45, 30), (46, 30), (47, 30)]:
    px[x, y] = 7                                       # red Poke Ball
im.save(FRONT)
print('done')
