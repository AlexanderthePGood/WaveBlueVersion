#!/usr/bin/env python3
"""Port Emerald Legacy's item price changes into src/data/items.h.

usage: port_legacy_prices.py LEGACY_CHECKOUT PRET_BASE_ITEMS_H   (run from the repo root)
Only items whose price Legacy changed (vs. the pret commit Legacy started from)
are touched; their price becomes Legacy's value, regardless of I_PRICE.
"""
import re, sys
L, BASE = sys.argv[1], sys.argv[2]
def prices(t):
    return {m.group(1): m.group(2) for m in re.finditer(r'\[(ITEM_\w+)\]\s*=\s*\{.*?\.price = (\d+)', t, re.S)}
leg = prices(open(L + '/src/data/items.h').read()); base = prices(open(BASE).read())
RENAME = {'ITEM_X_DEFEND': 'ITEM_X_DEFENSE', 'ITEM_X_SPECIAL': 'ITEM_X_SP_ATK'}
changed = {RENAME.get(k, k): v for k, v in leg.items() if base.get(k) != v}
path = 'src/data/items.h'; text = open(path).read(); n = 0; miss = []
for item, price in changed.items():
    m = re.search(r'\n    \[%s\] =\s*\{.*?\n    \},' % item, text, re.S)
    if not m: miss.append(item); continue
    blk, k = re.subn(r'\.price = [^,\n]+,', '.price = %s, // Emerald Legacy' % price, m.group(0), count=1)
    if k: text = text[:m.start()] + blk + text[m.end():]; n += 1
open(path, 'w').write(text)
print('changed', n, 'missing', miss)
