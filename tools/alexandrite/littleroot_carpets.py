#!/usr/bin/env python3
"""Brendan's (blue) and May's (pink) bedroom carpets -> forest green.
The carpet colours (palette 6 slots 10-12 and 13-15 of brendans_mays_house) are shared with
windows, TV, clocks etc., so the carpet metatiles (664-685) move to the unused palette 12,
a copy of palette 6 with both carpet ranges set to green. Palette 6 itself stays vanilla.
May's 1F dining rug reuses five of her carpet metatiles; it gets vanilla copies (new ids
708-712) so it keeps its original pink, like Brendan's 1F rug keeps its blue.
Run on vanilla files: python3 tools/alexandrite/littleroot_carpets.py"""
import struct, sys
sys.path.insert(0, 'tools/alexandrite')
from dark_player_palettes import rd, wr, gba
D = 'data/tilesets/secondary/brendans_mays_house/'
cols = rd(D + 'palettes/06.pal')
if cols[13] != (213, 123, 172):
    sys.exit('palette 6 is not vanilla')
MAIN, EDGE, DOTS = gba((34, 85, 48)), gba((52, 110, 64)), gba((120, 170, 110))
cols[10], cols[11], cols[12] = MAIN, EDGE, DOTS   # Brendan: 10 main, 11 edge, 12 dots
cols[13], cols[15], cols[14] = MAIN, EDGE, DOTS   # May: 13 main, 15 edge, 14 dots
wr(D + 'palettes/12.pal', cols)
b = bytearray(open(D + 'metatiles.bin', 'rb').read())
a = open(D + 'metatile_attributes.bin', 'rb').read()
if len(b) != 196 * 16 or len(a) != 196 * 2:
    sys.exit('metatiles are not vanilla')
RUG = [675, 677, 683, 684, 685]
new = {m: 708 + i for i, m in enumerate(RUG)}
for m in RUG:
    b += b[(m - 512) * 16:(m - 511) * 16]
    a += a[(m - 512) * 2:(m - 511) * 2]
open(D + 'metatile_attributes.bin', 'wb').write(a)
MAP = 'data/layouts/LittlerootTown_MaysHouse_1F/map.bin'
raw = open(MAP, 'rb').read()
blk = list(struct.unpack('<%dH' % (len(raw) // 2), raw))
blk = [(x & ~0x3FF) | new[x & 0x3FF] if (x & 0x3FF) in new else x for x in blk]
open(MAP, 'wb').write(struct.pack('<%dH' % len(blk), *blk))
for m in range(664 - 512, 686 - 512):
    for k in range(8):
        o = m * 16 + k * 2
        e = struct.unpack_from('<H', b, o)[0]
        if e >> 12 == 6:
            struct.pack_into('<H', b, o, (e & 0x0FFF) | (12 << 12))
        elif e >> 12 not in (0, 12):
            sys.exit('unexpected palette %d in metatile %d' % (e >> 12, m + 512))
open(D + 'metatiles.bin', 'wb').write(b)
print('done')
