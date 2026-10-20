"""Zapisuje plan zalania Afryki do moda. Uzycie: apply.py [apply]"""
import os, re, sys, json, random
import numpy as np
from collections import deque
from PIL import Image
from common import *
from nd import flood, dilate, erode
APPLY = len(sys.argv) > 1 and sys.argv[1] == 'apply'
M = lambda *p: os.path.join(MOD, *p)
z = np.load('plan.npz'); new = z['new'].copy(); I = z['I']; X0, Y0 = [int(v) for v in z['off']]
lake_ids = set(int(v) for v in z['lake_ids']); drown = set(int(v) for v in z['drown']); partial = set(int(v) for v in z['partial'])
cids = [int(v) for v in z['cids']]; comp = [int(v) for v in z['comp']]
img, ids, defs = load_map()
H, W = ids.shape; h, w = new.shape
st = load_states(); p2s = {p: s for s, d in st.items() for p in d['prov']}
prot = {int(k) for k in json.load(open('protected.json'))}
typ = lambda p: 'lake' if p in lake_ids else (defs[p][4] if p in defs else '?')
def comps(mask):
    seen = np.zeros_like(mask); out = []
    for y, x in np.argwhere(mask):
        if not seen[y, x]:
            c = flood(mask, (y, x)); seen |= c; out.append(c)
    return out
# --- X-crossing: zmieniamy piksel jeziora (albo dowolny) na sasiada
for it in range(200):
    a, b, c, d = new[:-1, :-1], new[:-1, 1:], new[1:, :-1], new[1:, 1:]
    x4 = (a != b) & (a != c) & (a != d) & (b != c) & (b != d) & (c != d)
    pts = np.argwhere(x4)
    if not len(pts): break
    for y, x in pts:
        cell = [(y, x), (y, x+1), (y+1, x), (y+1, x+1)]
        lk = [q for q in cell if new[q] in lake_ids] or cell
        q = lk[0]; others = [new[r] for r in cell if r != q]
        # zastap wartoscia sasiada w kwadracie, ktory tez jest jeziorem albo pierwszym
        repl = [v for v in others if v in lake_ids] or others
        new[q] = repl[0]
print('X-crossing naprawione w', it, 'przebiegach')
# --- spojnosc wszystkich zmienionych prowincji
changed = set(np.unique(I[new != I]).tolist()) | set(np.unique(new[new != I]).tolist())
for p in sorted(changed):
    cs = comps(new == p)
    if p in drown or (p in lake_ids and not cs):
        if not cs: raise SystemExit('jezioro %d bez pikseli' % p)
    if not cs: raise SystemExit('prowincja %d bez pikseli' % p)
    if len(cs) > 1:
        cs.sort(key=lambda c: -c.sum())
        for c in cs[1:]:
            dd = dilate(c) & ~c
            same = [q for q in new[dd] if q != p and (typ(q) == typ(p) or (p in lake_ids) == (q in lake_ids))]
            if p not in lake_ids:
                same = [q for q in new[dd] if q not in lake_ids and q != p and p2s.get(q) == p2s.get(p)] or [q for q in new[dd] if q != p]
            else:
                same = [q for q in new[dd] if q in lake_ids and q != p] or [q for q in new[dd] if q != p]
            new[c] = max(set(same), key=same.count)
a, b, c, d = new[:-1, :-1], new[:-1, 1:], new[1:, :-1], new[1:, 1:]
assert not ((a != b) & (a != c) & (a != d) & (b != c) & (b != d) & (c != d)).any(), 'X-crossing zostal'
for p in sorted(changed):
    assert len(comps(new == p)) == 1, ('niespojna', p)
# jeziora nie dotykaja morza
lk = np.isin(new, list(lake_ids))
sea = np.vectorize(lambda p: p in defs and defs[p][4] == 'sea' and p not in lake_ids)(new)
assert not (dilate(lk) & sea).any(), 'jezioro przy morzu'
print('kontrole OK; zmienione prowincje:', len(changed))
np.save('final_new.npy', new)
if not APPLY: raise SystemExit('na sucho')

def save_bmp(arr, path, mode, pal=None):
    tmp = path + '.tmp.bmp'
    im = Image.fromarray(arr, mode)
    if pal: im.putpalette(pal)
    im.save(tmp); data = open(tmp, 'rb').read(); os.remove(tmp)
    with open(path, 'r+b') as f: f.write(data); f.truncate()
# 1. definition + kolory
used = {tuple(int(v) for v in defs[p][1:4]) for p in defs}
random.seed(2077)
newdefs = []
color = {p: tuple(int(v) for v in defs[p][1:4]) for p in changed if p in defs}
for p in sorted(lake_ids - set(defs)):
    while True:
        c = (random.randint(10, 250), random.randint(10, 250), random.randint(10, 250))
        if c not in used: used.add(c); break
    color[p] = c; newdefs.append('%d;%d;%d;%d;lake;false;lakes;0' % ((p,) + c))
assert sorted(lake_ids - set(defs)) == list(range(max(defs) + 1, max(defs) + 1 + len(lake_ids - set(defs))))
raw = open(M('map', 'definition.csv'), 'rb').read().decode('latin-1')
lines = raw.split('\n')
for i, ln in enumerate(lines):
    a = ln.rstrip('\r').split(';')
    if len(a) >= 8 and a[0].isdigit() and int(a[0]) in drown:
        end = '\r' if ln.endswith('\r') else ''
        lines[i] = ';'.join(a[:4] + ['lake', 'false', 'lakes', '0'] + a[8:]) + end
eol = '\r' if lines[0].endswith('\r') else ''
txt = '\n'.join(lines).rstrip('\r\n') + eol + '\n' + ''.join(l + eol + '\n' for l in newdefs)
open(M('map', 'definition.csv'), 'wb').write(txt.encode('latin-1'))
# 2. provinces.bmp
for y, x in np.argwhere(new != I):
    img[Y0 + y, X0 + x] = color[int(new[y, x])]
save_bmp(img, M('map', 'provinces.bmp'), 'RGB')
full = ids.copy(); full[Y0:Y0+h, X0:X0+w] = new
# 3. heightmap
hm = np.array(Image.open(M('map', 'heightmap.bmp')))
dist = np.zeros((h, w), int); cur = lk.copy(); k = 0
while cur.any(): dist[cur] = k; cur = erode(cur); k += 1
hs = hm[Y0:Y0+h, X0:X0+w].copy()
hs[lk] = np.minimum(hs[lk], np.maximum(87, 93 - dist[lk])).astype(hs.dtype)
landnew = ~lk & np.isin(new, list(changed))
low = landnew & (hs < 95); print('lad za nisko (podniesiony do 95):', int(low.sum())); hs[low] = 95
hm[Y0:Y0+h, X0:X0+w] = hs
save_bmp(hm, M('map', 'heightmap.bmp'), 'L')
# 4. rzeki
riv = Image.open(M('map', 'rivers.bmp')); pal = riv.getpalette(); r = np.array(riv)
rs = r[Y0:Y0+h, X0:X0+w].copy()
print('piksele rzek w jeziorach:', int((rs[lk] < 254).sum()))
rs[lk] = 255
isr = rs < 254
near = dilate(dilate(lk))
def rn(y, x): return [(ny, nx) for ny, nx in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)) if 0 <= ny < h and 0 <= nx < w and isr[ny, nx]]
# znaczniki 1/2 przy jeziorze bez sensu -> zwykla rzeka
for y, x in np.argwhere(isr & near & ((rs == 1) | (rs == 2))):
    nb = [rs[q] for q in rn(y, x) if rs[q] >= 3]
    rs[y, x] = nb[0] if nb else 3
fixed = 0
for c in comps(isr):
    if not (c & near).any(): continue
    if (rs[c] == 0).any(): continue
    ends = [(y, x) for y, x in np.argwhere(c) if len(rn(y, x)) <= 1]
    ends_l = [e for e in ends if near[e]] or ends
    if ends_l: rs[ends_l[0]] = 0; fixed += 1
print('nowe zrodla rzek:', fixed)
r[Y0:Y0+h, X0:X0+w] = rs
save_bmp(r, M('map', 'rivers.bmp'), 'P', pal)
json.dump({'changed': sorted(changed)}, open('changed.json', 'w'))
print('mapa zapisana')
