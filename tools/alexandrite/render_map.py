#!/usr/bin/env python3
"""Render a map layout to PNG (both layers), for previewing palette changes.
Usage: python3 tools/alexandrite/render_map.py <LayoutName> <out.png> [scale] [--slots]"""
import json, struct, sys
import numpy as np
from PIL import Image

def tileset_dir(sym):
    import re
    name = re.sub(r'(?<!^)(?=[A-Z])', '_', sym.replace('gTileset_', '')).lower()
    for kind in ('primary', 'secondary'):
        import os
        d = 'data/tilesets/%s/%s/' % (kind, name)
        if os.path.isdir(d): return d
    raise SystemExit('no tileset dir for ' + sym)

def rdpal(p): return [tuple(int(v) for v in l.split()) for l in open(p).read().splitlines()[3:19]]

def load(layout):
    L = {l['name']: l for l in json.load(open('data/layouts/layouts.json'))['layouts'] if 'name' in l}[layout]
    pd, sd = tileset_dir(L['primary_tileset']), tileset_dir(L['secondary_tileset'])
    def tiles(d):
        a = np.array(Image.open(d + 'tiles.png'))
        return [a[(i // (a.shape[1] // 8)) * 8:(i // (a.shape[1] // 8)) * 8 + 8, (i % (a.shape[1] // 8)) * 8:(i % (a.shape[1] // 8)) * 8 + 8] for i in range(a.shape[0] * a.shape[1] // 64)]
    T = tiles(pd) + [np.zeros((8, 8), np.uint8)] * (512 - len(tiles(pd))) + tiles(sd)
    pals = [rdpal(pd + 'palettes/%02d.pal' % i) for i in range(6)] + [rdpal(sd + 'palettes/%02d.pal' % i) for i in range(6, 13)]
    def mts(d): b = open(d + 'metatiles.bin', 'rb').read(); return [struct.unpack('<8H', b[i:i + 16]) for i in range(0, len(b), 16)]
    M = mts(pd); M = M + [(0,) * 8] * (512 - len(M)) + mts(sd)
    blk = struct.unpack('<%dH' % (L['width'] * L['height']), open(L['blockdata_filepath'], 'rb').read())
    return L, T, pals, M, blk

def render(layout, scale=3):
    L, T, pals, M, blk = load(layout)
    W, H = L['width'] * 16, L['height'] * 16
    img = np.zeros((H, W, 3), np.uint8); img[:] = pals[0][0]
    used = set()
    for i, b in enumerate(blk):
        mt = M[b & 0x3FF]; bx, by = (i % L['width']) * 16, (i // L['width']) * 16
        for layer in range(2):
            for k in range(4):
                e = mt[layer * 4 + k]; t = T[e & 0x3FF] if (e & 0x3FF) < len(T) else T[0]
                if e & 0x400: t = t[:, ::-1]
                if e & 0x800: t = t[::-1]
                p = e >> 12; x, y = bx + (k % 2) * 8, by + (k // 2) * 8
                for yy in range(8):
                    for xx in range(8):
                        c = t[yy, xx]
                        if c or layer == 0:
                            if p < len(pals): img[y + yy, x + xx] = pals[p][c]; used.add((p, int(c)))
    return Image.fromarray(img).resize((W * scale, H * scale), Image.NEAREST), used

if __name__ == '__main__':
    im, used = render(sys.argv[1], int(sys.argv[3]) if len(sys.argv) > 3 else 3)
    im.save(sys.argv[2])
