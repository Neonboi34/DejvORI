"""Kawalki prowincji (lad/morze w oknie Mu) -> sasiad tego samego typu; prowincje przez szew -> strona wiekszosci; coastal z mapy."""
import os, json
import numpy as np
from collections import Counter
from common import *
from nd import flood, dilate
from bmpraw import Bmp
img, ids, defs = load_map(); H, W = ids.shape
j = json.load(open('mu12.json')); touch = set(j['land']) | set(j['sea'])
X0, Y0, w, h = 4900, 650, 2450, 1250; XS = (X0 + np.arange(w)) % W
win = ids[Y0:Y0 + h][:, XS].copy(); seam = int(np.nonzero(XS == 0)[0][0])
T = np.vectorize(lambda p: defs[p][4])(win)
side = np.zeros((h, w), bool); side[:, seam:] = True
ids0 = np.load('ids0.npy'); vnc = set()
def comps(mask):
    seen = np.zeros_like(mask); out = []
    for y, x in np.argwhere(mask):
        if not seen[y, x]:
            c = flood(mask, (y, x)); seen |= c; out.append(c)
    return out
pb = Bmp(os.path.join(MOD, 'map', 'provinces.bmp')); pix = pb.pixels()
col = {p: tuple(int(v) for v in defs[p][1:4]) for p in defs}
fixed = 0
for it in range(5):
    ch = 0
    for p in sorted(touch):
        m = win == p
        if not m.any(): continue
        # strona szwu
        if (m & side).any() and (m & ~side).any():
            small = (m & side) if (m & side).sum() < (m & ~side).sum() else (m & ~side)
            m_small = small
        else: m_small = None
        cs = comps(m) if m_small is None else [m & ~m_small, m_small]
        if m_small is None:
            if len(cs) <= 1: continue
            # kawalek zawierajacy piksele z gry zostaje (wyspa z gry), reszta do sasiadow
            cs.sort(key=lambda c: (-(ids0[Y0:Y0 + h][:, XS][c] == p).sum(), -c.sum()))
            rest = cs[1:]
        else:
            rest = comps(m_small)
        for c in rest:
            sd = side[tuple(np.argwhere(c)[0])]
            d = dilate(c) & ~c & (side == sd)
            nb = [int(q) for q in win[d] if int(q) != p and defs[int(q)][4] == defs[p][4]]
            if not nb: continue
            q = Counter(nb).most_common(1)[0][0]; win[c] = q
            ys, xs = np.nonzero(c); pix[Y0 + ys, XS[xs]] = col[q]; ch += 1
    fixed += ch
    if not ch: break
print('naprawione kawalki', fixed)
pb.put(pix); pb.save()
ids[Y0:Y0 + h, XS] = win
# coastal z mapy dla prowincji w oknie
A = np.concatenate([win[:-1].ravel(), win[:, :-1].ravel()]); B = np.concatenate([win[1:].ravel(), win[:, 1:].ravel()])
k = A != B; nbr = {}
for a, b in set(zip(A[k].tolist(), B[k].tolist())): nbr.setdefault(a, set()).add(b); nbr.setdefault(b, set()).add(a)
p_ = os.path.join(MOD, 'map', 'definition.csv'); lines = open(p_, 'rb').read().decode('latin-1').split('\n'); n = 0
inwin = set(int(v) for v in np.unique(win))
for i, ln in enumerate(lines):
    a = ln.rstrip('\r').split(';')
    if len(a) >= 8 and a[0].isdigit() and int(a[0]) in inwin:
        pv = int(a[0]); typ = a[4]
        if typ == 'lake': continue
        want = any(defs[q][4] == ('sea' if typ == 'land' else 'land') for q in nbr.get(pv, ()))
        allw = (pv in touch) or (typ == 'sea')
        if allw and (a[5] == 'true') != want:
            a[5] = 'true' if want else 'false'; lines[i] = ';'.join(a) + ('\r' if ln.endswith('\r') else ''); n += 1
open(p_, 'wb').write('\n'.join(lines).encode('latin-1'))
print('coastal poprawione', n)
