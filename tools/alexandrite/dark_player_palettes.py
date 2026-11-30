#!/usr/bin/env python3
"""Alexandrite dark player palettes: whites become lilac, outfit colours much darker.
Applies to the current purple palettes (run once; idempotence via --from-git HEAD~ not needed).
Usage: python3 tools/alexandrite/dark_player_palettes.py [preview.png]
"""
import colorsys, sys
import numpy as np
from PIL import Image

LILAC, LILAC2 = (200, 168, 236), (164, 132, 205)   # replaces white (14) and off-white (9)
DARK = 0.55                                         # value multiplier for outfit colours
FILES = {
    'graphics/object_events/palettes/brendan.pal': ('brendan', False),
    'graphics/object_events/palettes/may.pal': ('may', False),
    'graphics/object_events/palettes/brendan_reflection.pal': ('brendan', True),
    'graphics/object_events/palettes/may_reflection.pal': ('may', True),
    'graphics/trainers/palettes/brendan.pal': ('brendan', False),
    'graphics/trainers/palettes/may.pal': ('may', False),
    'graphics/trainers/palettes/brendan_front.pal': ('brendan', False),
    'graphics/trainers/palettes/may_front.pal': ('may', False),
}
OUTFIT = {'brendan': [5, 6, 7, 8, 10, 11, 12, 13], 'may': [5, 6, 10, 11, 12, 13]}
FRONT_RED = {'graphics/trainers/palettes/brendan_front.pal': 7, 'graphics/trainers/palettes/may_front.pal': 9}

def rd(p): return [tuple(int(v) for v in l.split()) for l in open(p).read().splitlines()[3:19]]
def wr(p, cols):
    nl = '\r\n' if b'\r\n' in open(p, 'rb').read() else '\n'
    open(p, 'w', newline='').write(nl.join(['JASC-PAL', '0100', '16'] + ['%d %d %d' % c for c in cols]) + nl)
def gba(c): return tuple((v >> 3) * 255 // 31 for v in c)
def darken(c, f):
    h, s, v = colorsys.rgb_to_hsv(*[x / 255 for x in c])
    return tuple(int(round(x * 255)) for x in colorsys.hsv_to_rgb(h, min(1, s * 1.1), v * f))
def mix(c, w): return tuple(int(round(a + (255 - a) * w)) for a in c)

def transform(path, cols):
    who, refl = FILES[path]
    out = list(cols)
    for s in OUTFIT[who]:
        if FRONT_RED.get(path) == s: continue
        out[s] = darken(cols[s], DARK)
    out[14] = LILAC
    out[9] = LILAC2
    if refl:   # reflections are drawn lighter
        for s in OUTFIT[who] + [9, 14]:
            out[s] = mix(out[s], 0.3)
    return [gba(c) for c in out]

if __name__ == '__main__':
    before = {p: rd(p) for p in FILES}
    after = {p: transform(p, c) for p, c in before.items()}
    if len(sys.argv) > 1:
        def render(png, pal, crop=None, scale=4):
            im = Image.open(png).convert('P'); im = im.crop(crop) if crop else im
            im.putpalette(sum((list(c) for c in pal), []) + [0] * (768 - 48))
            return im.convert('RGB').resize((im.width * scale, im.height * scale), Image.NEAREST)
        rows = []
        for who in ('brendan', 'may'):
            ow = 'graphics/object_events/pics/people/%s/walking.png' % who
            fr = 'graphics/trainers/front_pics/%s.png' % who
            bk = 'graphics/trainers/back_pics/%s.png' % who
            for state in (before, after):
                parts = [render(ow, state['graphics/object_events/palettes/%s.pal' % who], (0, 0, 144, 32)),
                         render(fr, state['graphics/trainers/palettes/%s_front.pal' % who], scale=2),
                         render(bk, state['graphics/trainers/palettes/%s.pal' % who], (0, 0, 64, 64), scale=2)]
                w = sum(p.width for p in parts) + 40; h = max(p.height for p in parts)
                row = Image.new('RGB', (w, h), (115, 197, 164)); x = 0
                for p in parts: row.paste(p, (x, 0)); x += p.width + 20
                rows.append(row)
        W = max(r.width for r in rows); H = sum(r.height + 10 for r in rows)
        sheet = Image.new('RGB', (W, H), (40, 40, 40)); y = 0
        for r in rows: sheet.paste(r, (0, y)); y += r.height + 10
        sheet.save(sys.argv[1])
    else:
        for p, c in after.items(): wr(p, c)
        print('written')
