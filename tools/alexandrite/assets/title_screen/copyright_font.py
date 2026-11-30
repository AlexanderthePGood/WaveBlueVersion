import numpy as np
G = {
'E': ['######','##....','#####.','##....','######'],
'I': ['####','.##.','.##.','.##.','####'],
'r': ['.....','##.##','####.','##...','##...'],
'b': ['##...','#####','##.##','##.##','#####'],
'i': ['##','..','##','##','##'],
'l': ['##','##','##','##','##'],
'n': ['.....','#####','##.##','##.##','##.##'],
'g': ['.....','#####','##.##','#####','...##','####.'],
'e': ['.....','.###.','#####','##...','.####'],
'a': ['.....','.####','##.##','##.##','.####'],
'c': ['.....','.####','##...','##...','.####'],
',': ['..','..','..','..','##','#.'],
' ': ['..','..','..','..','..'],
'2': ['####.','...##','.###.','##...','#####'],
'0': ['.###.','##.##','##.##','##.##','.###.'],
'6': ['.###.','##...','####.','##.##','.###.'],
'.': ['..','..','..','..','##'],
}
def copyright_strip(text='2026 Erbil Engineering, Inc.', width=160, centre=None):
    vanilla = np.array(__import__('PIL.Image',fromlist=['x']).open(
        '/tmp/claude-0/-home-user/2f1c4aa6-4943-59c6-b5e6-f5aa85ea2846/scratchpad/pret/repo/graphics/title_screen/press_start.png'))
    tiles=[vanilla[(i//20)*8:(i//20)*8+8,(i%20)*8:(i%20)*8+8] for i in range(60)]
    van=np.hstack([tiles[i] for i in range(21,41)])
    copy_sym = van[:, 0:9]            # the (c) symbol with its outline
    body = np.zeros((8, 400), bool); x = 0
    for ch in text:
        g = G[ch]; w = len(g[0])
        for r, row in enumerate(g):
            for c, v in enumerate(row):
                if v == '#': body[1 + r, x + c] = True
        x += w + 1
    body = body[:, :x - 1]
    h, w = body.shape
    out = np.zeros((8, w + 2), np.uint8)
    M = np.zeros_like(out, bool); M[:, 1:w + 1] = body
    o = M.copy(); o[1:] |= M[:-1]; o[:-1] |= M[1:]; o[:, 1:] |= M[:, :-1]; o[:, :-1] |= M[:, 1:]
    out[o] = 1
    shade = {1: 5, 2: 5, 3: 4, 4: 3, 5: 3, 6: 3}
    for y in range(8):
        out[y][M[y]] = shade.get(y, 3)
    line = np.hstack([copy_sym, np.zeros((8, 1), np.uint8), out])
    strip = np.zeros((8, width), np.uint8)
    off = (width - line.shape[1]) // 2 if centre is None else int(round(centre - line.shape[1] / 2))
    off = max(0, min(width - line.shape[1], off))
    strip[:, off:off + line.shape[1]] = line
    return strip, line.shape[1]
if __name__ == '__main__':
    s, w = copyright_strip(); print('width', w)
    for row in s: print(''.join(' #-=+@'[v] for v in row))
