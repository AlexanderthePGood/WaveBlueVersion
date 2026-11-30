#!/usr/bin/env python3
"""Littleroot Town only: flower petals become Alexandrite dark purple.
The flower metatile (general #4) and its palette are shared by every town, so this
copies general palette 2 into the unused Petalburg secondary palette 11 with purple
petals, adds a copy of metatile 4 that uses it, and points Littleroot's flower blocks
at the copy. Other maps keep their red flowers. Run once.
"""
import struct, shutil, sys
sys.path.insert(0, 'tools/alexandrite')
from dark_player_palettes import rd, wr, gba

GEN, SEC = 'data/tilesets/primary/general/', 'data/tilesets/secondary/petalburg/'
NEW_PAL = 11
pal = rd(GEN + 'palettes/02.pal')
# 9 = petal outside (dark), 10 = mid, 11 = inside (light)
for s, c in {9: (64, 30, 104), 10: (96, 52, 144), 11: (124, 82, 176)}.items():
    pal[s] = gba(c)
wr(SEC + 'palettes/%02d.pal' % NEW_PAL, pal)

g = open(GEN + 'metatiles.bin', 'rb').read()
flower = list(struct.unpack('<8H', g[4 * 16:5 * 16]))
new = [(e & 0x0FFF) | (NEW_PAL << 12) if e >> 12 == 2 else e for e in flower]
mt = open(SEC + 'metatiles.bin', 'rb').read()
new_id = 512 + len(mt) // 16
open(SEC + 'metatiles.bin', 'wb').write(mt + struct.pack('<8H', *new))
ga = open(GEN + 'metatile_attributes.bin', 'rb').read()
sa = open(SEC + 'metatile_attributes.bin', 'rb').read()
open(SEC + 'metatile_attributes.bin', 'wb').write(sa + ga[4 * 2:5 * 2])

MAP = 'data/layouts/LittlerootTown/map.bin'
blk = list(struct.unpack('<%dH' % (len(open(MAP, 'rb').read()) // 2), open(MAP, 'rb').read()))
n = 0
for i, b in enumerate(blk):
    if b & 0x3FF == 4:
        blk[i] = (b & ~0x3FF) | new_id; n += 1
open(MAP, 'wb').write(struct.pack('<%dH' % len(blk), *blk))
print('new metatile', new_id, 'blocks changed', n)
