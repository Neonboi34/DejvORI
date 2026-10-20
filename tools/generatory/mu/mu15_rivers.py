"""Mu: rzeki od nowa z obecnej heightmapy i ladu (po archipelagu). Systemy rzeczne z doplywami, ujscie do morza.
python mu15_rivers.py [apply]"""
import os, sys, heapq
import numpy as np
from collections import defaultdict
from common import *
from bmpraw import Bmp
from nd import dilate
from PIL import Image
M = lambda *p: os.path.join(MOD, *p)
APPLY = 'apply' in sys.argv
rng = np.random.default_rng(15)
TH = int(os.environ.get('TH', 220))      # prog przeplywu (px)
MAIN_MIN, TRIB_MIN = 30, 10               # min. dlugosc rzeki glownej i doplywu
img, ids, defs = load_map(); H, W = ids.shape
X0, Y0, w, h = 4900, 650, 2450, 1250
XS = (X0 + np.arange(w)) % W
win = ids[Y0:Y0 + h][:, XS]
st = load_states(); mu = {p for s, d in st.items() if d['owner'] in MU_TAGS for p in d['prov']}
LAND = np.isin(win, list(mu))
SEA = np.isin(win, [p for p in defs if defs[p][4] in ('sea', 'lake')])
hb = Bmp(M('map', 'heightmap.bmp')); hm_all = hb.pixels(); hm = hm_all[Y0:Y0 + h][:, XS].astype(float)
# szum, zeby rzeki meandrowaly, a nie szly po prostych
def noise(scales):
    out = np.zeros((h, w))
    for s in scales:
        g = rng.random((h // s + 2, w // s + 2)).astype(np.float32)
        out += np.array(Image.fromarray(g).resize(((w // s + 2) * s, (h // s + 2) * s), Image.BICUBIC))[:h, :w] / len(scales)
    return out
route = hm + 6 * noise([32, 16, 8]); jit = rng.random((h, w))
coast = LAND & dilate(SEA)
parent = np.full((h, w, 2), -1, np.int32); seen = ~LAND.copy()
pq = []
for y, x in np.argwhere(coast):
    seen[y, x] = True; pq.append((route[y, x], int(y), int(x)))
heapq.heapify(pq); order = []
while pq:
    e, y, x = heapq.heappop(pq); order.append((y, x))
    for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
        if 0 <= ny < h and 0 <= nx < w and not seen[ny, nx]:
            seen[ny, nx] = True; ne = max(route[ny, nx], e + 0.01 + 0.5 * jit[ny, nx])
            parent[ny, nx] = (y, x); heapq.heappush(pq, (ne, ny, nx))
acc = np.ones((h, w))
for y, x in reversed(order):
    py, px = parent[y, x]
    if py >= 0: acc[py, px] += acc[y, x]
river = LAND & (acc >= TH)
children = defaultdict(list)
for y, x in np.argwhere(river):
    py, px = parent[y, x]
    if py >= 0 and river[py, px]: children[(py, px)].append((int(y), int(x)))
def cut_up(v):
    stack = [v]
    while stack:
        u = stack.pop()
        if river[u]: river[u] = False; stack += children.pop(u, [])
    pv = tuple(parent[v])
    if pv in children and v in children[pv]: children[pv].remove(v)
def rn(y, x): return [(a, b) for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)) if 0 <= a < h and 0 <= b < w and river[a, b]]
def rd(y, x): return [(a, b) for a, b in ((y + 1, x + 1), (y - 1, x - 1), (y + 1, x - 1), (y - 1, x + 1)) if 0 <= a < h and 0 <= b < w and river[a, b]]
for it in range(40):
    changed = False
    for y, x in [tuple(map(int, v)) for v in np.argwhere(river)]:
        if not river[y, x]: continue
        par = tuple(parent[y, x]); ok = {par} | set(children[(y, x)])
        # zle styki: na krzyz z obca galezia, po skosie z czymkolwiek poza rodzina (rodzic/dziadek/dzieci/wnuki)
        fam = set(ok) | {tuple(parent[par])} if par[0] >= 0 else set(ok)
        for c in children[(y, x)]: fam |= set(children.get(c, []))
        if par[0] >= 0: fam |= set(children.get(par, []))      # rodzenstwo przy zbiegu
        bad = [q for q in rn(y, x) if q not in ok] + [q for q in rd(y, x) if q not in fam]
        if bad:
            q = bad[0]; cut_up((y, x) if acc[y, x] <= acc[q] else q); changed = True
    # ujscia obok siebie (dwie rzeki do morza w odstepie < 3 px)
    if not changed: break
# za krotkie: najpierw doplywy, potem cale systemy
def seg_len(v):  # dlugosc odcinka od v w gore do zrodla po glownej galezi
    n = 0
    while True:
        n += 1; ch = [c for c in children.get(v, []) if river[c]]
        if not ch: return n
        v = max(ch, key=lambda c: acc[c])
for _ in range(15):
    cut = 0
    for (py, px), ch in list(children.items()):
        if not river[py, px]: continue
        ch = [c for c in ch if river[c]]
        if len(ch) < 2: continue
        main = max(ch, key=lambda c: acc[c])
        for c in ch:
            if c != main and seg_len(c) < TRIB_MIN: cut_up(c); cut += 1
    if not cut: break
mouths = [tuple(map(int, v)) for v in np.argwhere(river) if not river[tuple(parent[tuple(v)])] or parent[tuple(v)][0] < 0]
for m in mouths:
    if seg_len(m) < MAIN_MIN: cut_up(m)
mouths = [m for m in mouths if river[m]]
# ujscia za blisko siebie (rownolegle rzeki): zostaje wieksza
for m in sorted(mouths, key=lambda m: acc[m]):
    if any(o != m and river[o] and abs(o[0] - m[0]) + abs(o[1] - m[1]) < 12 and acc[o] >= acc[m] for o in mouths): cut_up(m)
mouths = [m for m in mouths if river[m]]
# ujscie musi stykac sie z woda na krzyz; rodzic ujscia to pierwszy piksel przybrzezny
for m in mouths:
    y, x = m
    assert any(SEA[a, b] for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1))), m
# zbieg max 2 doplywow w jednym pikselu (gra nie lubi 4 sasiadow)
for v, ch in list(children.items()):
    ch = sorted([c for c in ch if river[c]], key=lambda c: -acc[c])
    if river[v] and len(ch) > 2:
        for c in ch[2:]: cut_up(c)
src = [tuple(map(int, v)) for v in np.argwhere(river) if not [c for c in children.get(tuple(map(int, v)), []) if river[c]]]
lv = np.log(np.maximum(acc, 1) / TH)
widx = np.clip(3 + (lv / np.log(60) * 8).astype(int), 3, 11)
rv = np.full((h, w), 255, np.uint8); rv[river] = widx[river]
for v in src: rv[v] = 0
nred = 0
for (py, px), ch in children.items():
    ch = [c for c in ch if river[c]]
    if len(ch) > 1 and river[py, px]:
        main = max(ch, key=lambda c: acc[c])
        for c in ch:
            if c != main: rv[c] = 1; nred += 1
print('rzek (ujsc):', len(mouths), 'zrodel', len(src), 'doplywow', nred, 'pikseli', int(river.sum()))
assert len(src) == len(mouths) + nred
v = np.zeros((h, w, 3), np.uint8); v[LAND] = (90, 160, 80); v[SEA] = (30, 50, 110); v[river] = (255, 255, 255); v[rv == 0] = (0, 255, 0); v[rv == 1] = (255, 0, 0)
ys, xs = np.nonzero(LAND); Image.fromarray(v[ys.min():ys.max(), xs.min():xs.max()]).save(os.environ.get('PREVIEW', 'mu15.png'))
if not APPLY: sys.exit()
rb = Bmp(M('map', 'rivers.bmp')); r = rb.pixels()
rw = r[Y0:Y0 + h][:, XS].copy()
A = dilate(dilate(LAND)) & ~LAND   # otoczka: brzeg morza
rw[LAND] = rv[LAND]; rw[A & SEA] = 254
r[Y0:Y0 + h, XS] = rw; rb.put(r); rb.save()
# heightmapa: lad Mu (i rzeki) nad poziomem wody
hw = hm_all[Y0:Y0 + h][:, XS].copy(); low = LAND & (hw < 95); hw[low] = 95
hm_all[Y0:Y0 + h, XS] = hw; hb.put(hm_all); hb.save()
print('zapisane; podniesione piksele ladu', int(low.sum()))
