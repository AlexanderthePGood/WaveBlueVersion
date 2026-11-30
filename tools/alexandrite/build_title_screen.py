#!/usr/bin/env python3
"""Alexandrite title screen: writes the Flygon background, palette, version banner
and copyright line into graphics/title_screen/ from tools/alexandrite/assets/title_screen.
Run from the repo root: python3 tools/alexandrite/build_title_screen.py
"""
import os, struct, sys
import numpy as np
from PIL import Image

A = 'tools/alexandrite/assets/title_screen/'
T = 'graphics/title_screen/'
sys.path.insert(0, A)
CLOUDS = {2: (200, 170, 240), 12: (120, 80, 170)}  # scrolling mist stays on, in lavender
BG_PAL = 14

def read_pal(p):
    return [tuple(int(v) for v in l.split()) for l in open(p).read().splitlines()[3:19]]

def write_pal(p, cols):
    nl = '\r\n' if b'\r\n' in open(p, 'rb').read() else '\n'
    open(p, 'w', newline='').write(nl.join(['JASC-PAL', '0100', '16'] + ['%d %d %d' % c for c in cols]) + nl)

# --- background (BG0, char base 2: must stay under 512 tiles or it overwrites the clouds)
layer = Image.open(A + 'background_layer.png')
lp = layer.getpalette()[:48]
pal = [tuple(lp[i * 3:i * 3 + 3]) for i in range(16)]
for s, c in CLOUDS.items():
    pal[s] = c
write_pal(T + 'rayquaza_and_clouds.pal', pal)

px = np.array(layer)
assert px.shape == (160, 240)
tiles, index, tmap = [], {}, [0] * 1024
blank = np.zeros((8, 8), np.uint8)
tiles.append(blank); index[blank.tobytes()] = (0, 0)
for ty in range(20):
    for tx in range(30):
        t = px[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8]
        found = None
        for flip, v in ((0, t), (1, t[:, ::-1]), (2, t[::-1, :]), (3, t[::-1, ::-1])):
            if v.tobytes() in index:
                found = (index[v.tobytes()][0], flip); break
        if found is None:
            index[t.tobytes()] = (len(tiles), 0); tiles.append(t); found = (len(tiles) - 1, 0)
        tmap[ty * 32 + tx] = found[0] | (found[1] << 10) | (BG_PAL << 12)
assert len(tiles) <= 512, len(tiles)
rows = (len(tiles) + 15) // 16
sheet = np.zeros((rows * 8, 128), np.uint8)
for i, t in enumerate(tiles):
    sheet[(i // 16) * 8:(i // 16) * 8 + 8, (i % 16) * 8:(i % 16) * 8 + 8] = t
im = Image.fromarray(sheet, 'P')
im.putpalette(sum((list(c) for c in pal), []) + [0] * (768 - 48))
im.save(T + 'rayquaza.png')
open(T + 'rayquaza.bin', 'wb').write(struct.pack('<1024H', *tmap))
print('background tiles:', len(tiles))

# --- version banner (8bpp sprite, 128x32, own 16-colour palette)
Image.open(A + 'alexandrite_version.png').save(T + 'emerald_version.png')

# --- copyright line: tiles 21-40 of press_start.png
from copyright_font import G
def copyright_strip(van_tiles, text='2026 Erbil Engineering, Inc.', width=160, centre=70):
    copy_sym = np.hstack(van_tiles)[:, 0:9]
    body = np.zeros((8, 400), bool); x = 0
    for ch in text:
        g = G[ch]
        for r, row in enumerate(g):
            for c, v in enumerate(row):
                if v == '#': body[1 + r, x + c] = True
        x += len(g[0]) + 1
    body = body[:, :x - 1]
    w = body.shape[1]
    out = np.zeros((8, w + 2), np.uint8)
    M = np.zeros_like(out, bool); M[:, 1:w + 1] = body
    o = M.copy(); o[1:] |= M[:-1]; o[:-1] |= M[1:]; o[:, 1:] |= M[:, :-1]; o[:, :-1] |= M[:, 1:]
    out[o] = 1
    shade = {1: 5, 2: 5, 3: 4, 4: 3, 5: 3, 6: 3}
    for y in range(8):
        out[y][M[y]] = shade.get(y, 3)
    line = np.hstack([copy_sym, np.zeros((8, 1), np.uint8), out])
    strip = np.zeros((8, width), np.uint8)
    off = max(0, min(width - line.shape[1], int(round(centre - line.shape[1] / 2))))
    strip[:, off:off + line.shape[1]] = line
    return strip

ps = Image.open(T + 'press_start.png')
pa = np.array(ps)
TILE = lambda i: (slice((i // 20) * 8, (i // 20) * 8 + 8), slice((i % 20) * 8, (i % 20) * 8 + 8))
van = [pa[TILE(i)].copy() for i in range(21, 41)]
if not os.path.exists(A + 'press_start_vanilla_copyright.npy'):
    np.save(A + 'press_start_vanilla_copyright.npy', np.array(van))
van = list(np.load(A + 'press_start_vanilla_copyright.npy'))
strip = copyright_strip(van)
for k, i in enumerate(range(21, 41)):
    pa[TILE(i)] = strip[:, k * 8:k * 8 + 8]
out = Image.fromarray(pa, 'P'); out.putpalette(ps.getpalette())
if 'transparency' in ps.info: out.info['transparency'] = ps.info['transparency']
out.save(T + 'press_start.png')
print('done')
