#!/usr/bin/env python3
"""May's room carpet (pink, palette 6 slots 13-15 of brendans_mays_house) -> Alexandrite
dark purple with lilac dots. The same slots tint the wall clocks in both houses.
Run once on the vanilla palette: python3 tools/alexandrite/mays_room_carpet.py"""
import sys
sys.path.insert(0, 'tools/alexandrite')
from dark_player_palettes import rd, wr, gba
P = 'data/tilesets/secondary/brendans_mays_house/palettes/06.pal'
cols = rd(P)
if cols[13] != (213, 123, 172):
    sys.exit('palette is not vanilla')
cols[13] = gba((96, 52, 144))     # carpet
cols[15] = gba((124, 82, 176))    # carpet edge
cols[14] = gba((206, 170, 240))   # dots: lilac
wr(P, cols)
print('done')
