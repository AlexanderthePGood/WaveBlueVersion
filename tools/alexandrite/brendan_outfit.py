#!/usr/bin/env python3
"""Brendan outfit (Alexander, 2026-11-30): hat and torso dark purple, trousers purple,
shoes brown. Overworld/back sprites share slots, so they are recoloured by palette; the
front battle sprite has its own palette and is re-indexed by body region.
Run from the repo root after the earlier palette scripts: python3 tools/alexandrite/brendan_outfit.py
"""
import sys
sys.path.insert(0, 'tools/alexandrite')
from PIL import Image
from dark_player_palettes import rd, wr, gba, mix

DP = [(124, 82, 176), (100, 60, 150), (78, 42, 124), (56, 26, 96), (40, 16, 72)]   # dark purple, light->dark
P = [(150, 104, 206), (122, 78, 180), (96, 56, 150)]                               # purple (trousers)
BR = [(150, 98, 56), (104, 64, 36)]                                                # brown (shoes)
LILAC = (205, 172, 238)

# overworld: hat 9/14 (+5 outline, 10/11 band), torso 8 (+13), legs 13/10/4, wristband 12
OW = {14: DP[0], 9: DP[1], 5: DP[3], 8: DP[2], 11: DP[4], 6: DP[2], 7: DP[3],
      13: P[1], 10: P[2], 12: BR[0], 4: BR[1]}
# back sprite (hat and torso only)
BACK = {14: DP[0], 9: DP[1], 5: DP[2], 6: DP[3], 7: DP[4], 8: DP[4],
        10: DP[1], 11: DP[2], 12: DP[1], 13: DP[3]}

def recolour(path, slots, reflection=False):
    cols = rd(path)
    for s, c in slots.items():
        cols[s] = gba(mix(c, 0.3) if reflection else c)
    wr(path, cols)

recolour('graphics/object_events/palettes/brendan.pal', OW)
recolour('graphics/object_events/palettes/brendan_reflection.pal', OW, reflection=True)
recolour('graphics/trainers/palettes/brendan.pal', BACK)

# front sprite: own palette, pixels re-indexed by region
FRONT = 'graphics/trainers/front_pics/brendan.png'
PAL = 'graphics/trainers/palettes/brendan_front.pal'
cols = rd(PAL)
for s, c in {5: DP[1], 6: DP[2], 8: DP[3], 9: P[0], 10: P[1], 11: P[2], 12: BR[0], 13: BR[1], 14: LILAC}.items():
    cols[s] = gba(c)
wr(PAL, cols)
# vanilla meaning of the old slots: 9/14 white, 5>6>7>8 navy, 10>11 green, 12>13 red
LIGHT, MID, DARK = {9, 14}, {5, 10, 12}, {6, 7, 8, 11, 13}
im = Image.open(FRONT); px = im.load()
if any(px[x, y] == 12 for x in range(64) for y in range(51, 64)):
    sys.exit('front sprite already re-indexed (run once only)')
for y in range(64):
    for x in range(64):
        v = px[x, y]
        if v in (0, 1, 2, 3, 4, 7, 15):   # transparent, skin, red Poke Ball, outline
            continue
        band = 0 if v in LIGHT else 1 if v in MID else 2
        if 18 <= y <= 19 and v in LIGHT:
            px[x, y] = 14                      # eye whites
        elif y >= 51:
            px[x, y] = (12, 12, 13)[band]      # shoes
        elif y >= 38:
            px[x, y] = (9, 10, 11)[band]       # trousers
        else:
            px[x, y] = (5, 6, 8)[band]         # hat, torso, arms
im.save(FRONT)
print('done')
