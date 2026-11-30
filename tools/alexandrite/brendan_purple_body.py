#!/usr/bin/env python3
"""Brendan: shirt/trousers (slots 5-8, navy in vanilla) become the dominant dark purple; accents 10/11/13 deepen.
Usage: python3 tools/alexandrite/brendan_purple_body.py [preview.png]"""
import sys
sys.path.insert(0, 'tools/alexandrite')
from dark_player_palettes import rd, wr, gba, mix
RAMP = {5: (150, 102, 206), 6: (122, 78, 180), 7: (100, 58, 156), 8: (86, 44, 138),
        10: (80, 36, 128), 13: (60, 22, 104), 11: (38, 10, 68)}   # body ramp + darker accent purples
FILES = {'graphics/object_events/palettes/brendan.pal': False,
         'graphics/object_events/palettes/brendan_reflection.pal': True,
         'graphics/trainers/palettes/brendan.pal': False,
         'graphics/trainers/palettes/brendan_front.pal': False}
def transform(p, cols):
    out = list(cols)
    for s, c in RAMP.items():
        if p.endswith('brendan_front.pal') and s == 7: continue   # red Poke Ball slot
        out[s] = gba(mix(c, 0.3) if FILES[p] else c)
    return out
if __name__ == '__main__':
    for p in FILES: wr(p, transform(p, rd(p)))
    print('written')
