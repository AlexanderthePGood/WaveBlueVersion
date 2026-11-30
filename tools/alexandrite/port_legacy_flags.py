#!/usr/bin/env python3
"""Add Emerald Legacy's new flags to include/constants/flags.h.

usage: port_legacy_flags.py LEGACY_CHECKOUT   (run from the repo root)
Each Legacy flag that expansion doesn't define takes over an unused flag slot
(the same slot as in Legacy when it's free here, otherwise the next free one).
"""
import re, sys
L = sys.argv[1]
pat = re.compile(r'^#define (FLAG_\w+)\s+(0x[0-9A-Fa-f]+|\d+)\b', re.M)
leg = [(n, int(v, 0)) for n, v in pat.findall(open(L + '/include/constants/flags.h').read())]
path = 'include/constants/flags.h'; text = open(path).read()
have = set(re.findall(r'^#define (FLAG_\w+)', text, re.M))
import subprocess
def referenced(name):  # a FLAG_UNUSED_* that scripts or C code still use is not free
    r = subprocess.run(['grep', '-rlw', name, 'data', 'src', '--include=*.inc', '--include=*.s', '--include=*.c', '--include=*.h', '--include=*.json'], capture_output=True, text=True)
    return bool(r.stdout.strip())
unused = {}
for m in re.finditer(r'^#define (FLAG_UNUSED_\w+)\s+(0x[0-9A-Fa-f]+|\d+)\b.*$', text, re.M):
    if not referenced(m.group(1)): unused[int(m.group(2), 0)] = m.group(0)
added, moved = [], []
new = [(n, v) for n, v in leg if n not in have and not n.startswith('FLAG_UNUSED')]
# keep runs of consecutive Legacy values contiguous (C code may index them as base + i)
runs, cur = [], []
for n, v in sorted(new, key=lambda t: t[1]):
    if cur and v != cur[-1][1] + 1:
        runs.append(cur); cur = []
    cur.append((n, v))
if cur: runs.append(cur)
def free_block(size, prefer):
    if all(prefer + i in unused for i in range(size)): return prefer
    for s0 in sorted(unused):
        if all(s0 + i in unused for i in range(size)): return s0
    raise SystemExit('no free block of %d flags' % size)
for run in runs:
    base = free_block(len(run), run[0][1])
    for i, (name, val) in enumerate(run):
        slot = base + i
        line = unused.pop(slot)
        text = text.replace(line, '#define %-40s 0x%X // Emerald Legacy' % (name, slot), 1)
        added.append(name)
        if slot != val: moved.append('%s 0x%X->0x%X' % (name, val, slot))
open(path, 'w').write(text)
print('added', len(added), 'runs', len(runs), 'moved', len(moved), moved[:6])
