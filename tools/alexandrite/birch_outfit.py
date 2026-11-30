#!/usr/bin/env python3
"""Professor Birch (Alexander, 2026-11-30): brown shorts become purple, and the overworld
sprite is recoloured to match his intro picture (grey coat shading, dark grey shirt
instead of green, brown hair instead of red-brown). The overworld Birch gets his own
palette (prof_birch.pal) so the ~50 NPCs sharing npc_3.pal are untouched.
Run once on the vanilla files: python3 tools/alexandrite/birch_outfit.py
"""
import sys
sys.path.insert(0, 'tools/alexandrite')
from PIL import Image
from dark_player_palettes import rd, wr, gba

PURPLE_LIGHT, PURPLE = (96, 52, 144), (64, 30, 104)   # same dark purple as Brendan and May

# --- intro picture (own palette inside the png)
INTRO = 'graphics/birch_speech/birch.png'
im = Image.open(INTRO); px = im.load()
pal = im.getpalette()[:48]
if tuple(pal[11 * 3:11 * 3 + 3]) != (189, 156, 90):
    sys.exit('birch.png is not vanilla; restore it first')
for s, c in {11: PURPLE_LIGHT, 12: PURPLE}.items():
    pal[s * 3:s * 3 + 3] = list(gba(c))
for y in range(38, 52):                 # shorts: brown edges -> purple / dark outline
    for x in range(18, 46):
        if px[x, y] == 8: px[x, y] = 12
        elif px[x, y] == 13: px[x, y] = 6
full = im.getpalette(); full[:48] = pal; im.putpalette(full); im.save(INTRO)

# --- overworld sprite (new palette from npc_3.pal)
OW = 'graphics/object_events/pics/people/prof_birch.png'
cols = rd('graphics/object_events/palettes/npc_3.pal')
for s, c in {6: (148, 148, 148), 7: (98, 98, 115),          # coat shading -> intro greys
             9: (70, 80, 95), 10: (41, 57, 65),               # shirt -> intro dark grey
             11: (180, 115, 82), 12: (115, 74, 57), 13: (74, 49, 24),   # hair -> intro brown
             8: PURPLE}.items():                              # freed slot: purple shorts
    cols[s] = gba(c)
import shutil
shutil.copy('graphics/object_events/palettes/npc_3.pal', 'graphics/object_events/palettes/prof_birch.pal')
wr('graphics/object_events/palettes/prof_birch.pal', cols)
im = Image.open(OW); px = im.load()
for y in range(im.height):
    for x in range(im.width):
        if px[x, y] == 8:
            px[x, y] = 7                    # light shirt green merges into the light grey
        elif 27 <= y % 32 <= 28 and px[x, y] == 13:
            px[x, y] = 8                    # shorts -> purple
im.save(OW)
print('done')
