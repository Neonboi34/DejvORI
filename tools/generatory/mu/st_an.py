"""Analiza stanow Mu: wyspy, regiony, rozmiary + podglad."""
import os, re, sys
import numpy as np
from collections import defaultdict, Counter
from common import *
from PIL import Image
M = lambda *p: os.path.join(MOD, *p)
img, ids, defs = load_map(); H, W = ids.shape
st = load_states()
mu_states = sorted(s for s, d in st.items() if d['owner'] in MU_TAGS)
p2s = {p: s for s in mu_states for p in st[s]['prov']}
reg = {}
for f in os.listdir(M('map', 'strategicregions')):
    t = nocom(open(M('map', 'strategicregions', f), 'rb').read().decode('utf-8-sig'))
    for p in re.search(r'provinces\s*=\s*\{([^}]*)\}', t).group(1).split(): reg[int(p)] = f
A = np.concatenate([ids[:-1].ravel(), ids[:, :-1].ravel(), ids[:, -1]]); B = np.concatenate([ids[1:].ravel(), ids[:, 1:].ravel(), ids[:, 0]])
k = A != B; nbr = defaultdict(set)
for a, b in set(zip(A[k].tolist(), B[k].tolist())): nbr[a].add(b); nbr[b].add(a)
def comps(ps):
    ps = set(ps); out = []
    while ps:
        s = ps.pop(); c = {s}; q = [s]
        while q:
            for r in nbr[q.pop()]:
                if r in ps: ps.discard(r); c.add(r); q.append(r)
        out.append(c)
    return out
mu = set(p2s)
isl = comps(mu); print('wysp (lad Mu):', len(isl), 'rozmiary', sorted(len(c) for c in isl)[::-1][:20])
bad = 0
for s in mu_states:
    ps = st[s]['prov']; nc = len(comps(ps)); nr = len({reg[p] for p in ps})
    if nc > 1 or nr > 1: bad += 1
    print(s, st[s]['file'][:28].ljust(28), 'prow', len(ps), 'kawalki', nc, 'regiony', nr)
print('stanow z kawalkami/regionami:', bad)
print('regiony ladowe Mu:', Counter(reg[p] for p in mu).most_common())
