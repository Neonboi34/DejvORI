"""Mu -> archipelag: maska nowego ladu (kanaly z zakrzywionego Voronoia + zatoki). Wynik: mu11_shape.npz + podglad."""
import os, json
import numpy as np
from common import *
from nd import flood, dilate, erode
SEED = int(os.environ.get('MU_SEED', '77'))
rng = np.random.default_rng(SEED)
img, ids, defs = load_map(); st = load_states()
mu_states = [s for s, d in st.items() if d['owner'] in MU_TAGS]
muprov = {p for s in mu_states for p in st[s]['prov']}
W = 5632; X0, Y0, w, h = 4900, 650, 2450, 1250
XS = (X0 + np.arange(w)) % W
win = ids[Y0:Y0 + h][:, XS]
LAND = np.isin(win, list(muprov))
j1 = json.load(open('mu1.json')); abs_prov = set(j1['abs_prov'])
ids0 = np.load('ids0.npy'); w0 = ids0[Y0:Y0 + h][:, XS]
def comps(mask):
    seen = np.zeros_like(mask); out = []
    for y, x in np.argwhere(mask):
        if not seen[y, x]:
            c = flood(mask, (y, x)); seen |= c; out.append(c)
    return out
def box(a, r, n=1):
    for _ in range(n):
        c = np.cumsum(np.cumsum(np.pad(a, r + 1, mode='edge'), 0), 1); k = 2 * r + 1
        a = (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k])[:a.shape[0], :a.shape[1]] / (k * k)
    return a
def octave(s):
    a = rng.random((h // s + 3, w // s + 3)); a = np.kron(a, np.ones((s, s)))[:h, :w]; a = box(a, max(1, s // 2), 3)
    return (a - a.mean()) / (a.std() + 1e-9)
main = max(comps(LAND), key=lambda c: c.sum())
VISL = np.isin(w0, list(abs_prov)) & LAND
# pole wysp: szum fraktalny + premia dla pasma gor i srodkow ladu
z1 = np.load('mu1.npz'); B0 = z1['BAND']; ox, oy = int(z1['off'][0]) - X0, int(z1['off'][1]) - Y0
BAND = np.zeros((h, w), bool); BAND[oy:oy + B0.shape[0], ox:ox + B0.shape[1]] = B0
bandp = box(BAND.astype(float), 10, 2)
dco = np.zeros((h, w)); cur = main.copy()
for i in range(160): dco[cur] += 1; cur = erode(cur)
FRAC = float(os.environ.get('MU_FRAC', '0.55'))
score = 1.0 * octave(170) + 0.55 * octave(80) + 0.3 * octave(32) + 0.12 * octave(10) + 0.9 * bandp + 0.35 * np.clip(dco / 80, 0, 1)
score -= 0.6 * np.exp(-dco / 6)                      # postrzepione wybrzeze
score = 0.75 * octave(120) + 0.5 * octave(55) + 0.3 * octave(24) + 0.12 * octave(9) + 0.8 * bandp + 0.3 * np.clip(dco / 80, 0, 1) - 0.6 * np.exp(-dco / 6)
# szerokie krete ciesniny: granice zakrzywionego Voronoia z ~40 ziaren
pts = np.argwhere(main); dens = octave(220); seeds = []
for _ in range(30000):
    y, x = pts[rng.integers(len(pts))]
    r = 210 + 90 * np.tanh(dens[y, x])
    if all((y - a) ** 2 + (x - b) ** 2 > r * r for a, b in seeds): seeds.append((y, x))
print('ziarna wysp:', len(seeds))
yy, xx = np.mgrid[0:h, 0:w].astype(float)
wy = yy + 55 * octave(110) + 18 * octave(35); wx = xx + 55 * octave(110) + 18 * octave(35)
d1 = np.full((h, w), np.inf); d2 = np.full((h, w), np.inf)
for sy, sx in seeds:
    d = np.hypot(wy - sy, wx - sx); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
chan = (d2 - d1) < (9 + 10 * np.clip(octave(80) * 0.5 + 0.5, 0, 2))
thr = np.quantile(score[main & ~chan], 1 - FRAC)
NL = main & (score > thr) & ~chan
NL |= dilate(dilate(VISL)) & main
# sprzatanie: male wysepki bez wysp z gry -> woda; zamkniete jeziorka -> lad
for c in comps(NL):
    if c.sum() < 350 and not (c & VISL).any(): NL &= ~c
water = ~NL & ~(LAND & ~main) & ~np.isin(win, [p for p in defs if defs[p][4] == 'land' and p not in muprov])
edge = np.zeros_like(water); edge[0] = edge[-1] = True; edge[:, 0] = edge[:, -1] = True
ocean = np.zeros_like(water)
for y, x in np.argwhere(water & edge):
    if not ocean[y, x]: ocean |= flood(water, (y, x))
for c in comps(water & ~ocean): NL |= c
NL = erode(dilate(NL)) & main | (NL & VISL)
isl = comps(NL)
sz = sorted((int(c.sum()) for c in isl), reverse=True)
print('wysp:', len(isl), 'najwieksze', sz[:8], 'najmniejsze', sz[-5:], 'lad', int(NL.sum()), 'z', int(main.sum()))
np.savez_compressed('mu11_shape.npz', NL=NL, main=main)
from PIL import Image
v = np.zeros((h, w, 3), np.uint8); v[:] = (25, 40, 95); v[np.isin(win, [p for p in defs if defs[p][4] == 'land'])] = (190, 180, 150)
v[main] = (40, 70, 130); v[NL] = (90, 160, 80); v[VISL] = (220, 80, 60)
Image.fromarray(v[:, 50:2300]).resize((1500, 833), Image.LANCZOS).save('prev_archipelag.png')
