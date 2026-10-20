"""Kontrola jak w grze: prowincje < 8 px, spojnosc regionow strategicznych (piksele 4-sasiedztwo + adjacencies.csv)."""
import os, re
import numpy as np
from collections import defaultdict
from common import *
M = lambda *p: os.path.join(MOD, *p)
img, ids, defs = load_map(); H, W = ids.shape
cnt = np.bincount(ids[ids >= 0].ravel())
for p in defs:
    if p and p < len(cnt) and 0 < cnt[p] < 8: print('mala prowincja', p, cnt[p])
A = np.concatenate([ids[:-1].ravel(), ids[:, :-1].ravel(), ids[:, -1]]); B = np.concatenate([ids[1:].ravel(), ids[:, 1:].ravel(), ids[:, 0]])
k = A != B; nbr = defaultdict(set)
for a, b in set(zip(A[k].tolist(), B[k].tolist())): nbr[a].add(b); nbr[b].add(a)
for row in open(M('map', 'adjacencies.csv'), encoding='latin-1'):
    a_ = row.split(';')
    if len(a_) > 3 and a_[0].isdigit() and a_[1].isdigit(): nbr[int(a_[0])].add(int(a_[1])); nbr[int(a_[1])].add(int(a_[0]))
bad = 0
for f in sorted(os.listdir(M('map', 'strategicregions'))):
    t = nocom(open(M('map', 'strategicregions', f), 'rb').read().decode('utf-8-sig'))
    ps = {int(p) for p in re.search(r'provinces\s*=\s*\{([^}]*)\}', t).group(1).split()}
    if not ps or 'naval_terrain' not in t: continue
    s0 = next(iter(ps)); seen = {s0}; st = [s0]
    while st:
        for q in nbr[st.pop()]:
            if q in ps and q not in seen: seen.add(q); st.append(q)
    if seen != ps: bad += 1; print('rozbity region', f, sorted(ps - seen)[:10])
print('rozbitych morskich regionow:', bad)
