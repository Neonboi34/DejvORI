"""Mu, krok 3: pliki obrazkowe mapy i definition.csv. Uzycie: mu3_map.py [apply]"""
import os, sys, json, random, shutil
import numpy as np
from common import *
from nd import dilate, erode
from bmpraw import Bmp
APPLY = len(sys.argv) > 1 and sys.argv[1] == 'apply'
M = lambda *p: os.path.join(MOD, 'map', *p)
G = lambda *p: os.path.join(GAME, 'map', *p)
z = np.load('mu1.npz'); new = z['new']; R = z['R']; LAND = z['LAND']; BAND = z['BAND']
X0, Y0 = [int(v) for v in z['off']]
j1 = json.load(open('mu1.json')); j2 = json.load(open('mu2.json'))
abs_prov = set(j1['abs_prov']); full_sea = set(j1['full_sea']); part_sea = set(j1['part_sea'])
mu_ids = j1['mu_ids']; newids = j1['newids']
terr = {int(k): v for k, v in j2['terr'].items()}; coastal = set(j2['coastal'])
h, w = new.shape; W = 5632
XS = (X0 + np.arange(w)) % W                    # kolumny okna -> kolumny mapy
ys = slice(Y0, Y0 + h)
rng = np.random.default_rng(1932)

def box(a, r, n=1):
    for _ in range(n):
        c = np.cumsum(np.cumsum(np.pad(a, r + 1, mode='edge'), 0), 1)
        k = 2 * r + 1
        a = (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k])[:a.shape[0], :a.shape[1]] / (k * k)
    return a

# --- definition.csv
raw = open(M('definition.csv'), 'rb').read().decode('latin-1')
lines = raw.split('\n'); eol = '\r' if lines[0].endswith('\r') else ''
defs = {}; idx = {}
for i, ln in enumerate(lines):
    a = ln.rstrip('\r').split(';')
    if len(a) >= 8 and a[0].isdigit(): defs[int(a[0])] = a; idx[int(a[0])] = i
used = {tuple(a[1:4]) for a in defs.values()}
random.seed(1932)
color = {}
for p in newids:
    while True:
        c = (random.randint(8, 250), random.randint(8, 250), random.randint(8, 250))
        if tuple(map(str, c)) not in used: used.add(tuple(map(str, c))); break
    color[p] = c
# morza stykajace sie z Mu: coastal
A = np.concatenate([new[:-1].ravel(), new[:, :-1].ravel()]); B = np.concatenate([new[1:].ravel(), new[:, 1:].ravel()])
k = A != B; pairs = set(zip(A[k].tolist(), B[k].tolist())); pairs |= {(b, a) for a, b in pairs}
mus = set(mu_ids)
sea_touch = {b for a, b in pairs if a in mus and b not in mus}
for p in mu_ids:
    t = 'urban' if terr[p] == 'urban' else terr[p]
    row = [str(p)] + (list(map(str, color[p])) if p in color else defs[p][1:4]) + ['land', 'true' if p in coastal else 'false', t, '6']
    if p in idx:
        lines[idx[p]] = ';'.join(row + defs[p][8:]) + eol
    else:
        defs[p] = row
for p in sea_touch:
    if p in idx and defs[p][4] == 'sea' and defs[p][5] != 'true':
        a = defs[p][:]; a[5] = 'true'; lines[idx[p]] = ';'.join(a) + eol
txt = '\n'.join(lines).rstrip('\r\n') + eol + '\n' + ''.join(';'.join([str(p)] + list(map(str, color[p])) + ['land', 'true' if p in coastal else 'false', terr[p], '6']) + eol + '\n' for p in newids)
print('definition: nowe', len(newids), 'zmienione morza->lad', len(full_sea), 'morza przybrzezne', len(sea_touch))

# --- provinces.bmp
pb = Bmp(M('provinces.bmp')); pix = pb.pixels()
win = pix[ys][:, XS].copy()
chg = new != R
for p in set(int(v) for v in np.unique(new[chg])):
    c = color.get(p) or tuple(int(v) for v in defs[p][1:4])
    m = chg & (new == p); win[m] = c
pix[Y0:Y0 + h, XS] = win
# --- heightmap
hb = Bmp(M('heightmap.bmp')); hm = hb.pixels().astype(float)
orig = hm[ys][:, XS].copy()
BASE = {'plains': 100, 'forest': 102, 'jungle': 101, 'hills': 113, 'mountain': 128, 'urban': 100}
tid = {t: i for i, t in enumerate(BASE)}
T = np.zeros((h, w), int)
for p in mu_ids:
    T[new == p] = tid[terr[p]]
target = np.array(list(BASE.values()), float)[T]
target = box(target, 3, 2)
def smooth_noise(scale, n):
    a = rng.random((h // scale + 3, w // scale + 3))
    a = box(a, 1, n)
    a = np.kron(a, np.ones((scale, scale)))[:h, :w]
    if scale > 1: a = box(a, scale, 2)
    return (a - a.min()) / (a.max() - a.min())
n1 = smooth_noise(2, 2); n2 = smooth_noise(6, 2); n3 = smooth_noise(16, 2)
BANDc = BAND.copy()
for _ in range(3): BANDc = dilate(BANDc)
for _ in range(3): BANDc = erode(BANDc)
BANDc &= LAND
depth = np.zeros((h, w)); cur = BANDc.copy()
for i in range(14): depth[cur] += 1; cur = erode(cur)
depth = box(depth / 14.0, 2, 1)
ridge = 1 - np.abs(2 * n2 - 1)
hgt = target + (n1 - 0.5) * 4 + (n3 - 0.5) * 6 + depth * (25 + 55 * ridge)
dist = np.zeros((h, w)); cur = LAND.copy()
for i in range(8): dist[cur] += 1; cur = erode(cur)
hgt = np.where(dist < 8, np.minimum(hgt, 94 + 3.0 * dist), hgt)
isl = np.isin(R, list(abs_prov)) & LAND
hgt[isl] = np.maximum(hgt[isl], orig[isl])
hgt = np.clip(hgt, 95, 235)
win_h = orig.copy(); win_h[LAND] = hgt[LAND]
# woda przy nowym brzegu nie wyzej niz 92
sea_win = ~LAND & ~np.isin(R, [p for p in np.unique(R) if p in defs and defs[p][4] == 'land'])
near = dilate(dilate(LAND)) & sea_win
win_h[near] = np.minimum(win_h[near], 92)
hm[Y0:Y0 + h, XS] = win_h
# --- terrain.bmp (kopia z gry, malowanie)
tb = Bmp(G('terrain.bmp')); tp = tb.pixels()
twin = tp[ys][:, XS].copy()
v2 = smooth_noise(5, 2) > 0.5
IDX = {'plains': (0, 5), 'forest': (1, 4), 'jungle': (21, 22), 'hills': (17, 17), 'mountain': (20, 6), 'urban': (13, 13)}
for t, (a, b) in IDX.items():
    m = LAND & (T == tid[t]) & ~isl
    twin[m & ~v2] = a; twin[m & v2] = b
# grzbiety w gorach skaliste
twin[LAND & (depth > 0.6) & (ridge > 0.7) & ~isl] = 6
tp[Y0:Y0 + h, XS] = twin
# --- world_normal.bmp (pol rozdzielczosci)
nb = Bmp(G('world_normal.bmp')); nrm = nb.pixels().astype(float)
h2 = hm.reshape(1024, 2, 2816, 2).mean((1, 3))
gx = np.gradient(h2, axis=1); gy = np.gradient(h2, axis=0)
K = 0.045
vx, vy, vz = -K * gx, K * gy, np.ones_like(gx)
nn = np.sqrt(vx ** 2 + vy ** 2 + vz ** 2)
enc = np.stack([127 + 127 * vx / nn, 128 + 127 * vy / nn, 248 * vz / nn], -1)
Lfull = np.zeros((2048, W), bool); Lfull[Y0:Y0 + h, XS] = dilate(dilate(LAND))
L2 = Lfull.reshape(1024, 2, 2816, 2).any((1, 3))
nrm[L2] = enc[L2]
print('piksele ladu', int(LAND.sum()), 'wysokosc min/med/max', int(hgt[LAND].min()), int(np.median(hgt[LAND])), int(hgt[LAND].max()))
np.save('mu_T.npy', T)
from PIL import Image
Image.fromarray(np.clip((win_h - 80) * 1.6, 0, 255).astype(np.uint8)).resize((1150, 575)).save('prev_h.png')
pal = np.zeros((256, 3), np.uint8); pal[:] = (40, 60, 120)
for i, c in {0: (150, 190, 90), 5: (160, 200, 100), 1: (60, 120, 50), 4: (70, 130, 60), 21: (30, 100, 40), 22: (40, 110, 50), 17: (160, 150, 100), 20: (140, 120, 90), 6: (120, 110, 110), 13: (200, 60, 60), 3: (220, 200, 140), 11: (130, 120, 100)}.items(): pal[i] = c
Image.fromarray(pal[twin]).resize((1150, 575)).save('prev_t.png')
nwin = nrm[Y0 // 2:(Y0 + h) // 2][:, (XS[::2] // 2)]
Image.fromarray(np.clip(nwin, 0, 255).astype(np.uint8)).resize((1150, 575)).save('prev_n.png')
if not APPLY: raise SystemExit('na sucho')
open(M('definition.csv'), 'wb').write(txt.encode('latin-1'))
pb.put(pix); pb.save()
hb.put(np.clip(np.round(hm), 0, 255).astype(np.uint8)); hb.save()
tb.put(tp); tb.save(M('terrain.bmp'))
nb.put(np.clip(np.round(nrm), 0, 255).astype(np.uint8)); nb.save(M('world_normal.bmp'))
print('zapisane: definition, provinces, heightmap, terrain.bmp (nowy w modzie), world_normal.bmp (nowy w modzie)')
