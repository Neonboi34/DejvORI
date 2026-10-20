"""Mu: realistyczny teren - wysokosci, klimat, biomy, rzeki ze splywu, drzewa, normalne, teren prowincji.
Uzycie: mu9_terrain.py [apply]"""
import os, re, sys, json, heapq
import numpy as np
from collections import Counter, defaultdict
from common import *
from nd import dilate, erode
from bmpraw import Bmp
APPLY = len(sys.argv) > 1 and sys.argv[1] == 'apply'
M = lambda *p: os.path.join(MOD, 'map', *p)
W, H = 5632, 2048
rng = np.random.default_rng(2026)
img, ids, defs = load_map()
st = load_states()
mu_states = [s for s, d in st.items() if d['owner'] in MU_TAGS]
muprov = {p for s in mu_states for p in st[s]['prov']}
X0, Y0, w, h = 4900, 650, 2450, 1250
XS = (X0 + np.arange(w)) % W
win = ids[Y0:Y0 + h][:, XS]
LAND = np.isin(win, list(muprov))
SEA = np.isin(win, [p for p in defs if defs[p][4] in ('sea', 'lake')])
z1 = np.load('mu1.npz'); B0 = z1['BAND']; ox, oy = int(z1['off'][0]) - X0, int(z1['off'][1]) - Y0
BAND = np.zeros((h, w), bool); BAND[oy:oy + B0.shape[0], ox:ox + B0.shape[1]] = B0
j1 = json.load(open('mu1.json')); islands = set(j1['abs_prov'])

def box(a, r, n=1):
    for _ in range(n):
        c = np.cumsum(np.cumsum(np.pad(a, r + 1, mode='edge'), 0), 1); k = 2 * r + 1
        a = (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k])[:a.shape[0], :a.shape[1]] / (k * k)
    return a
def octave(scale):
    a = rng.random((h // scale + 3, w // scale + 3))
    a = np.kron(a, np.ones((scale, scale)))[:h, :w]
    a = box(a, max(1, scale // 2), 3)
    return (a - a.mean()) / (a.std() + 1e-9)
def fbm(scales, gain=0.55):
    out = np.zeros((h, w)); amp = 1.0; tot = 0
    for s in scales: out += amp * octave(s); tot += amp; amp *= gain
    return out / tot
def dist_in(mask, maxd):
    d = np.zeros((h, w)); cur = mask.copy()
    for i in range(maxd):
        if not cur.any(): break
        d[cur] += 1; cur = erode(cur)
    return d
# ---------- wysokosci
dcoast = dist_in(LAND, 220)
bandc = BAND.copy()
for _ in range(4): bandc = dilate(bandc)
for _ in range(4): bandc = erode(bandc)
bandc &= LAND
bdepth = dist_in(bandc, 40)
bdepth = box(bdepth, 3, 2)
prof = np.clip(bdepth / 18.0, 0, 1) ** 0.8
outside = ~bandc
dband = dist_in(outside & LAND, 60)                       # odleglosc od pasma (poza nim)
large = fbm([256, 128, 64])
mid = fbm([64, 32, 16])
small = fbm([8, 4, 2])
def ridged(scales):
    out = np.zeros((h, w)); amp = 1.0; tot = 0
    for s in scales:
        n = octave(s); r = 1 - np.abs(np.tanh(n * 0.8)); out += amp * r; tot += amp; amp *= 0.5
    return out / tot
rid = ridged([48, 24, 12, 6])
coastal = np.clip(dcoast / 70.0, 0, 1)
hgt = 96.5 + 9 * coastal ** 0.7 + 7 * np.clip(large, -1.5, 1.5) * coastal
hgt += prof * (28 + 105 * rid ** 2.2)                      # glowne pasmo: grzbiety i doliny
hgt += (outside & LAND) * 18 * np.exp(-dband / 14.0) * (0.4 + rid)   # pogorze
rl = 1 - np.abs(np.tanh(octave(110) * 1.1)); rl2 = 1 - np.abs(np.tanh(octave(48) * 1.1))
pres = np.clip(fbm([192, 96]) * 1.2 + 0.1, 0, 1)
sec = (np.clip(rl - 0.45, 0, None) / 0.55) ** 1.5 * pres + 0.35 * (np.clip(rl2 - 0.6, 0, None) / 0.4) ** 2 * pres  # wydluzone pasma
hgt += sec * 55 * np.clip((dcoast - 20) / 60, 0, 1) * (1 - prof)
# wulkany na dawnych wyspach
ids0 = np.load('ids0.npy'); w0 = ids0[Y0:Y0 + h][:, XS]
volc = np.zeros((h, w)); yy, xx = np.mgrid[0:h, 0:w]
for p in islands:
    m = (w0 == p) & LAND
    n = int(m.sum())
    if n < 60: continue
    cy, cx = np.argwhere(m).mean(0)
    amp = 75 if n > 150 else 35
    r = 5 + np.sqrt(n) / 1.5
    y0, y1, x0, x1 = int(max(0, cy - 3 * r)), int(min(h, cy + 3 * r)), int(max(0, cx - 3 * r)), int(min(w, cx + 3 * r))
    d2 = (yy[y0:y1, x0:x1] - cy) ** 2 + (xx[y0:y1, x0:x1] - cx) ** 2
    volc[y0:y1, x0:x1] = np.maximum(volc[y0:y1, x0:x1], amp * np.exp(-d2 / (2 * r * r)))
print('wulkany:', sum(1 for p in islands if ((w0 == p) & LAND).sum() >= 60))
hgt += volc
hgt += 3.0 * small + 2.0 * mid
# ---------- rzeki ze splywu (priority-flood od wybrzeza, 4-sasiedztwo)
coast_px = LAND & dilate(SEA)
route = hgt + 6 * fbm([24, 12, 6]); jit = rng.random((h, w))
filled = np.full((h, w), np.inf); parent = np.full((h, w, 2), -1, np.int32); seen = np.zeros((h, w), bool)
pq = []
for y, x in np.argwhere(coast_px):
    filled[y, x] = route[y, x]; seen[y, x] = True; pq.append((route[y, x], int(y), int(x)))
heapq.heapify(pq); order = []
while pq:
    e, y, x = heapq.heappop(pq); order.append((y, x))
    for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
        if 0 <= ny < h and 0 <= nx < w and LAND[ny, nx] and not seen[ny, nx]:
            seen[ny, nx] = True; ne = max(route[ny, nx], e + 0.01 + 0.6 * jit[ny, nx])
            filled[ny, nx] = ne; parent[ny, nx] = (y, x); heapq.heappush(pq, (ne, ny, nx))
acc = np.ones((h, w))
for y, x in reversed(order):
    py, px = parent[y, x]
    if py >= 0: acc[py, px] += acc[y, x]
TH = 700
river = LAND & (acc >= TH) & ~coast_px | (LAND & coast_px & (acc >= TH))
# zbior dzieci-rzek kazdego piksela
children = defaultdict(list)
for y, x in np.argwhere(river):
    py, px = parent[y, x]
    if py >= 0 and river[py, px]: children[(py, px)].append((int(y), int(x)))
# usun stykanie sie rzek, ktore nie sa rodzic-dziecko (rozne galezie obok siebie)
def rn(y, x): return [(a, b) for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)) if 0 <= a < h and 0 <= b < w and river[a, b]]
changed = True; it = 0
while changed and it < 30:
    changed = False; it += 1
    for y, x in np.argwhere(river):
        par = tuple(parent[y, x]); ok = {par} | set(children[(y, x)])
        bad = [q for q in rn(y, x) if q not in ok]
        if bad:
            # odcinamy mniejsza galaz od tego piksela w gore
            q = bad[0]
            victim = (y, x) if acc[y, x] <= acc[q] else q
            stack = [victim]
            while stack:
                v = stack.pop()
                if river[v]:
                    river[v] = False; stack += children.pop(v, [])
            pv = tuple(parent[victim])
            if pv in children and victim in children[pv]: children[pv].remove(victim)
            changed = True
# krotkie doplywy (< 14 px od zrodla do zbiegu) usuwamy, az do skutku
for _ in range(10):
    cut = 0
    for y, x in [tuple(map(int, v)) for v in np.argwhere(river)]:
        if not river[y, x] or children.get((y, x)): continue
        path = [(y, x)]; cur = (y, x)
        while True:
            par = tuple(parent[cur])
            if par[0] < 0 or not river[par]: break
            if len(children.get(par, [])) > 1: break
            path.append(par); cur = par
        par = tuple(parent[cur])
        is_trib = par[0] >= 0 and river[par]
        if (is_trib and len(path) < 10) or (not is_trib and len(path) < 14):
            for v in path: river[v] = False; children.pop(v, None)
            if is_trib and cur in children.get(par, []): children[par].remove(cur)
            cut += 1
    if not cut: break
lab_src = [(int(y), int(x)) for y, x in np.argwhere(river) if not children.get((int(y), int(x)))]
# szerokosc wg przeplywu
wid = np.zeros((h, w), np.uint8)
lv = np.log(np.maximum(acc, 1) / TH)
widx = np.clip(3 + (lv / np.log(40) * 8).astype(int), 3, 11)
wid[river] = widx[river]
rv = np.full((h, w), 255, np.uint8); rv[SEA] = 254; rv[river] = wid[river]
for y, x in lab_src: rv[y, x] = 0                    # zrodla
for (py, px), ch in children.items():
    if len(ch) > 1 and river[py, px]:
        main = max(ch, key=lambda c: acc[c])
        for c in ch:
            if c != main and river[c]: rv[c] = 1       # doplyw wpada do glownej
nriv = sum(1 for (py, px), ch in children.items() if not river[py, px])
# doliny
hgt[river] -= 1.5
hgt = np.where(LAND & (dcoast < 4), np.minimum(hgt, 95 + 1.5 * dcoast), hgt)
hgt = np.clip(hgt, 95, 240)
print('rzeki: piksele', int(river.sum()), 'zrodla', len(lab_src), 'wysokosc lad min/med/p90/max', int(hgt[LAND].min()), int(np.median(hgt[LAND])), int(np.percentile(hgt[LAND], 90)), int(hgt[LAND].max()))
# ---------- klimat i biomy
lat = (1361 - (Y0 + yy)) / 17.4
upw = np.zeros((h, w)); run = np.zeros(h)
for x in range(w - 1, -1, -1):                       # pasaty ze wschodu: maks. wysokosc na wschod (zanik)
    run = np.maximum(run * 0.985, np.where(LAND[:, x], hgt[:, x], 0)); upw[:, x] = run
shadow = np.clip((upw - hgt - 25) / 60, 0, 1) * (np.abs(lat) < 32)
wet = 0.78 - 0.35 * np.clip(dcoast / 70, 0, 1) - 0.6 * shadow + 0.32 * mid
wet += 0.15 * np.exp(-(lat / 9) ** 2) - 0.22 * np.exp(-((np.abs(lat) - 24) / 6) ** 2)
BIOMES = ['plains', 'forest', 'jungle', 'hills', 'mountain', 'desert', 'marsh']
bio = np.zeros((h, w), np.int8)
flat = box(np.abs(np.gradient(hgt, axis=0)) + np.abs(np.gradient(hgt, axis=1)), 2, 1)
bio[:] = 0
bio[wet > 0.52] = 1
bio[(wet > 0.72) & (np.abs(lat) < 18)] = 2
bio[wet < 0.18] = 5
bio[(hgt < 100) & (wet > 0.72) & (flat < 0.6) & (dcoast < 40) & (mid > 0.6)] = 6
bio[hgt > 118] = 3
bio[hgt > 145] = 4
# ---------- teren prowincji (przewaga pikseli; gory/wzgorza wg sredniej wysokosci)
terr = {}
for p in muprov:
    m = win == p
    if not m.any(): continue
    mh = hgt[m].mean(); c = Counter(bio[m].tolist())
    if mh > 150 or c[4] > 0.45 * m.sum(): terr[p] = 'mountain'
    elif mh > 122 or (c[3] + c[4]) > 0.45 * m.sum(): terr[p] = 'hills'
    else:
        low = Counter({k: v for k, v in c.items() if k not in (3, 4)})
        terr[p] = BIOMES[low.most_common(1)[0][0]] if low else 'hills'
cap = int(re.search(r'capital\s*=\s*(\d+)', open(os.path.join(MOD, 'history', 'countries', 'MUU - Mu.txt'), encoding='utf-8').read()).group(1))
capvp = int(re.search(r'victory_points\s*=\s*\{\s*(\d+)', nocom(st[cap]['raw'].decode('utf-8-sig'))).group(1))
terr[capvp] = 'urban'
print('teren prowincji:', Counter(terr.values()))
# ---------- terrain.bmp
TIDX = {0: (0, 5), 1: (1, 4), 2: (21, 22), 3: (17, 17), 4: (20, 6), 5: (3, 12), 6: (9, 9)}
var = octave(6) > 0
tb = Bmp(M('terrain.bmp')); tp = tb.pixels(); twin = tp[Y0:Y0 + h][:, XS].copy()
for b, (a1, a2) in TIDX.items():
    m = LAND & (bio == b); twin[m & ~var] = a1; twin[m & var] = a2
twin[LAND & (hgt > 185) & (rid > 0.75)] = 6
twin[LAND & (hgt > 225)] = 16
twin[LAND & (win == capvp)] = 13
# ---------- trees.bmp (z gry)
trb = Bmp(os.path.join(GAME, 'map', 'trees.bmp')); tr = trb.pixels(); S = W / tr.shape[1]
TY, TX = np.nonzero(np.ones_like(tr, bool)[int(Y0 / S):int((Y0 + h) / S)]); TY += int(Y0 / S)
gx = (TX * S).astype(int); gy = (TY * S).astype(int)
wx = (gx - X0) % W; ok = (wx < w) & (gy - Y0 >= 0) & (gy - Y0 < h)
TY, TX, wx, wy = TY[ok], TX[ok], wx[ok], (gy - Y0)[ok]
lm = LAND[wy, wx]; bb = bio[wy, wx]
rr = rng.random(len(TY))
tr[TY[lm], TX[lm]] = 0
f = lm & (bb == 1) & (rr < 0.75); tr[TY[f], TX[f]] = np.where(rr[f] < 0.37, 5, 6)
jg = lm & (bb == 2) & (rr < 0.85); tr[TY[jg], TX[jg]] = np.where(rr[jg] < 0.42, 28, 29)
hl = lm & (bb == 3) & (wet[wy, wx] > 0.5) & (rr < 0.3); tr[TY[hl], TX[hl]] = 5
# ---------- zapis
np.savez_compressed('mu9.npz', hgt=hgt, bio=bio, river=river)
json.dump({str(k): v for k, v in terr.items()}, open('mu9_terr.json', 'w'))
from PIL import Image
pal = np.array([(170, 190, 110), (60, 120, 50), (25, 95, 40), (160, 150, 100), (130, 115, 95), (220, 200, 140), (90, 130, 110)], np.uint8)
v = np.zeros((h, w, 3), np.uint8); v[:] = (30, 45, 100); v[LAND] = pal[bio[LAND]]
shade = np.clip(1 + np.gradient(hgt, axis=1) * 0.05 - np.gradient(hgt, axis=0) * 0.05, 0.55, 1.45)
v = np.where(LAND[..., None], np.clip(v * shade[..., None], 0, 255), v).astype(np.uint8)
v[river] = (40, 110, 230)
Image.fromarray(v[:, 50:2300]).resize((1500, 833), Image.LANCZOS).save('prev_biomy.png')
Image.fromarray(v[300:800, 800:1500]).save('prev_biomy_zoom.png')
if not APPLY: raise SystemExit('na sucho')
hb = Bmp(M('heightmap.bmp')); hm = hb.pixels()
hw = hm[Y0:Y0 + h][:, XS].copy(); hw[LAND] = np.round(hgt[LAND]).astype(np.uint8); hm[Y0:Y0 + h, XS] = hw
hb.put(hm); hb.save()
tp[Y0:Y0 + h, XS] = twin; tb.put(tp); tb.save()
trb.put(tr); trb.save(M('trees.bmp'))
rb = Bmp(M('rivers.bmp')); r = rb.pixels()
rw = r[Y0:Y0 + h][:, XS].copy(); rw[LAND] = rv[LAND]; rw[SEA & (rw >= 254)] = 254; r[Y0:Y0 + h, XS] = rw
# jeziora w calej mapie: tlo 254 (woda)
lakes = np.isin(ids, [p for p in defs if defs[p][4] == 'lake'])
r[lakes & (r >= 254)] = 254
rb.put(r); rb.save()
# normalne
nb = Bmp(M('world_normal.bmp')); nrm = nb.pixels().astype(float)
h2 = hm.astype(float).reshape(1024, 2, 2816, 2).mean((1, 3))
gxn = np.gradient(h2, axis=1); gyn = np.gradient(h2, axis=0); K = 0.045
vx, vy = -K * gxn, K * gyn; nn = np.sqrt(vx ** 2 + vy ** 2 + 1)
enc = np.stack([127 + 127 * vx / nn, 128 + 127 * vy / nn, 248 / nn], -1)
Lf = np.zeros((H, W), bool); Lf[Y0:Y0 + h, XS] = dilate(dilate(LAND))
L2 = Lf.reshape(1024, 2, 2816, 2).any((1, 3)); nrm[L2] = enc[L2]
nb.put(np.clip(np.round(nrm), 0, 255).astype(np.uint8)); nb.save()
# definition: teren prowincji
raw = open(M('definition.csv'), 'rb').read().decode('latin-1'); lines = raw.split('\n'); n = 0
for i, ln in enumerate(lines):
    a = ln.rstrip('\r').split(';')
    if len(a) >= 8 and a[0].isdigit() and int(a[0]) in terr and a[6] != terr[int(a[0])]:
        a[6] = terr[int(a[0])]; lines[i] = ';'.join(a) + ('\r' if ln.endswith('\r') else ''); n += 1
open(M('definition.csv'), 'wb').write('\n'.join(lines).encode('latin-1'))
print('zapisane; zmieniony teren', n, 'prowincji')
