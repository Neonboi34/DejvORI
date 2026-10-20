"""Kontrola rzek w oknie Mu wg zasad HOI4."""
import os, sys
import numpy as np
from collections import Counter
from common import *
from bmpraw import Bmp
from PIL import Image
M = lambda *p: os.path.join(MOD, *p)
img, ids, defs = load_map(); H, W = ids.shape
X0, Y0, w, h = 4900, 650, 2450, 1250
XS = (X0 + np.arange(w)) % W
r = Bmp(M('map', 'rivers.bmp')).pixels()[Y0:Y0 + h][:, XS]
win = ids[Y0:Y0 + h][:, XS]
water = np.isin(win, [p for p in defs if defs[p][4] in ('sea', 'lake')])
RV = r <= 11
st = load_states(); mu = {p for s, d in st.items() if d['owner'] in MU_TAGS for p in d['prov']}
MU = np.isin(win, list(mu))
def n4(m):
    c = np.zeros(m.shape, int)
    c[1:] += m[:-1]; c[:-1] += m[1:]; c[:, 1:] += m[:, :-1]; c[:, :-1] += m[:, 1:]
    return c
nb = n4(RV); nw = n4(water)
area = MU | (np.zeros_like(MU))
from nd import dilate
A = dilate(dilate(MU))
E = Counter()
E['rzeka na wodzie'] = int((RV & water & A).sum())
E['woda 254 na ladzie'] = int(((r == 254) & ~water & A).sum())
E['lad 255 na wodzie'] = int(((r == 255) & water & A).sum())
blk = RV[:-1, :-1] & RV[1:, :-1] & RV[:-1, 1:] & RV[1:, 1:]; E['bloki 2x2'] = int((blk & A[:-1, :-1]).sum())
# styk tylko po skosie (dwie rzeczne, brak wspolnego sasiada na krzyz)
d1 = RV[:-1, :-1] & RV[1:, 1:] & ~RV[1:, :-1] & ~RV[:-1, 1:]
d2 = RV[:-1, 1:] & RV[1:, :-1] & ~RV[:-1, :-1] & ~RV[1:, 1:]
E['skos bez krzyza'] = int(((d1 | d2) & A[:-1, :-1]).sum())
# skladowe 4-spojne
lab = np.full(RV.shape, -1, int); comps = []
for y, x in np.argwhere(RV & A):
    if lab[y, x] >= 0: continue
    q = [(y, x)]; lab[y, x] = len(comps); pts = []
    while q:
        a, b = q.pop(); pts.append((a, b))
        for c, d in ((a+1, b), (a-1, b), (a, b+1), (a, b-1)):
            if 0 <= c < h and 0 <= d < w and RV[c, d] and lab[c, d] < 0: lab[c, d] = len(comps); q.append((c, d))
    comps.append(pts)
bad = []
for i, pts in enumerate(comps):
    ys, xs = np.array(pts).T
    v = r[ys, xs]; src = int((v == 0).sum()); red = int((v == 1).sum())
    mouth = int((nw[ys, xs] > 0).sum())
    ends = int((nb[ys, xs] == 1).sum()) if len(pts) > 1 else 1
    prob = []
    if src == 0: prob.append('brak zrodla')
    if mouth == 0: prob.append('bez ujscia')
    if src != red + 1: prob.append('zrodla %d != doplywy %d + 1' % (src, red))
    if (nb[ys, xs] > 3).any(): prob.append('rozgalezienie 4')
    if len(pts) < 6: prob.append('krotka %d' % len(pts))
    if prob: bad.append((i, len(pts), prob, (int(XS[xs[0]]), Y0 + int(ys[0]))))
E['rzek'] = len(comps); E['rzek z bledem'] = len(bad)
print(dict(E))
for b in bad[:25]: print(b)
c = Counter(p for b in bad for p in [x.split(' ')[0] for x in b[2]]); print(c)
hm = Bmp(M('map', 'heightmap.bmp')).pixels()[Y0:Y0 + h][:, XS]
print('heightmap: rzeka na hm<95', int((RV & (hm < 95)).sum()), 'lad Mu hm<95', int((MU & (hm < 95)).sum()), 'woda hm>=95 przy Mu', int((water & A & (hm >= 95)).sum()))
vis = hm < 95
mouths = 0; dry = 0
for pts in comps:
    ys, xs = np.array(pts).T
    m = nw[ys, xs] > 0
    mouths += 1
    if not (n4(vis)[ys[m], xs[m]] > 0).any(): dry += 1
print('ujscia bez widocznej wody obok', dry, '/', mouths)
# podglad
v = np.zeros((h, w, 3), np.uint8); v[~water] = (90, 160, 80); v[water] = (30, 50, 110); v[vis & ~water] = (200, 60, 60); v[RV] = (255, 255, 255); v[r == 0] = (0, 255, 0); v[r == 1] = (255, 0, 0)
ys, xs = np.nonzero(MU); Image.fromarray(v[ys.min():ys.max(), xs.min():xs.max()]).save(os.environ.get('PREVIEW', 'riv.png'))
