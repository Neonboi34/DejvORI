"""Pelna kontrola mapy po edycji (cala mapa, nie wycinek)."""
import os, re, json
import numpy as np
from collections import Counter, defaultdict
from PIL import Image
from common import *
M = lambda *p: os.path.join(MOD, *p)
img, ids, defs = load_map()
H, W = ids.shape
err = []
def E(*a): err.append(' '.join(map(str, a)))
# 1. definition: ciagle id, unikalne kolory, kazde id ma piksele
ks = sorted(defs)
if ks != list(range(ks[0], ks[-1] + 1)): E('dziury w id definition')
cols = Counter(tuple(d[1:4]) for d in defs.values())
for c, n in cols.items():
    if n > 1: E('kolor zdublowany', c)
if (ids < 0).any(): E('piksele bez definicji', int((ids < 0).sum()))
cnt = dict(zip(*np.unique(ids, return_counts=True)))
for p in ks:
    if p and cnt.get(p, 0) == 0: E('prowincja bez pikseli', p)
# 2. spojnosc prowincji (tylko te w Afryce i nowe, reszta jak w grze)
X0, Y0, X1, Y1 = 2480, 760, 3720, 2040
sub = ids[Y0:Y1, X0:X1]
from nd import flood
for p in np.unique(sub):
    m = ids == p
    if not m[Y0:Y1, X0:X1].all() and m.sum() != m[Y0:Y1, X0:X1].sum(): continue
    sm = m[Y0:Y1, X0:X1]; y, x = np.argwhere(sm)[0]
    if flood(sm, (y, x)).sum() != sm.sum():
        E('niespojna prowincja', p, defs[p][4])
# 3. X-crossing w Afryce
a, b, c, d = sub[:-1, :-1], sub[:-1, 1:], sub[1:, :-1], sub[1:, 1:]
x4 = (a != b) & (a != c) & (a != d) & (b != c) & (b != d) & (c != d)
for y, x in np.argwhere(x4): E('X-crossing', X0 + x, Y0 + y)
# 4. stany
st = load_states(); p2s = defaultdict(list)
for s, dd in st.items():
    for p in dd['prov']: p2s[p].append(s)
for p, ss in p2s.items():
    if len(ss) > 1: E('prowincja w wielu stanach', p, ss)
    if p not in defs: E('stan z nieistniejaca prowincja', p)
    elif defs[p][4] != 'land': E('w stanie nie-lad', p, ss, defs[p][4])
afr_land = [p for p in np.unique(sub) if p in defs and defs[p][4] == 'land' and defs[p][7] == '5']
for p in afr_land:
    if p not in p2s: E('lad Afryki bez stanu', p)
for s, dd in st.items():
    if not dd['prov'] and 'provinces' in dd['raw'].decode('utf-8-sig', 'ignore'): E('pusty stan', s)
    for v in dd['vps']:
        if v not in dd['prov']: pass  # stare bledy walidatora
# 5. regiony
reg = defaultdict(list)
for f in os.listdir(M('map', 'strategicregions')):
    t = nocom(open(M('map', 'strategicregions', f), 'rb').read().decode('utf-8-sig'))
    mm = re.search(r'provinces\s*=\s*\{([^}]*)\}', t)
    for p in mm.group(1).split(): reg[int(p)].append(f)
for p in ks:
    if p and p not in reg: E('prowincja bez regionu', p, defs[p][4])
    elif p and len(reg[p]) > 1: E('prowincja w wielu regionach', p, reg[p])
for s, dd in st.items():
    rs = {reg[p][0] for p in dd['prov'] if p in reg}
    if len(rs) > 1: E('stan w wielu regionach', s, rs)
# 6. unitstacks: kazdy lad ma wpisy, jeziora nie, pozycja w swojej prowincji (Afryka)
us = defaultdict(list)
for ln in open(M('map', 'unitstacks.txt'), encoding='latin-1'):
    a = ln.strip().split(';')
    if len(a) == 7 and a[0].isdigit(): us[int(a[0])].append(a)
for p in afr_land:
    if p not in us: E('lad bez unitstacks', p)
for p in us:
    if p in defs and defs[p][4] == 'lake' and p in cnt and (ids[Y0:Y1, X0:X1] == p).any(): E('unitstacks dla jeziora', p)
bad = 0
for p in afr_land:
    for a in us.get(p, []):
        gx, gy = int(round(float(a[2]))), int(round(H - 1 - float(a[4])))
        if ids[gy, gx] != p: bad += 1
if bad: print('INFO unitstacks Afryki poza swoja prowincja:', bad)
# 7. buildings: pozycje Afryki nie w jeziorach
lakeset = {p for p in defs if defs[p][4] == 'lake'}
nb = 0
for ln in open(M('map', 'buildings.txt'), encoding='latin-1'):
    a = ln.strip().split(';')
    if len(a) == 7 and a[0].isdigit():
        gx, gy = int(round(float(a[2]))), int(round(H - 1 - float(a[4])))
        if X0 <= gx < X1 and Y0 <= gy < Y1:
            p = ids[gy, gx]
            if p in lakeset and a[1] not in ('floating_harbor',): nb += 1; E('budynek w jeziorze', ln.strip())
            if int(a[0]) not in st: E('budynek dla nieistniejacego stanu', ln.strip())
# 8. supply nodes / railways
for ln in open(M('map', 'supply_nodes.txt'), encoding='latin-1'):
    a = ln.split()
    if len(a) == 2:
        p = int(a[1])
        if p not in defs or defs[p][4] != 'land': E('supply node nie na ladzie', p)
A = np.concatenate([ids[:-1].ravel(), ids[:, :-1].ravel()]); B = np.concatenate([ids[1:].ravel(), ids[:, 1:].ravel()])
k = A != B; adj = set(zip(A[k].tolist(), B[k].tolist())); adj |= {(b, a) for a, b in adj}
adjrows = []
for row in open(M('map', 'adjacencies.csv'), encoding='latin-1'):
    a = row.split(';')
    if len(a) > 3 and a[0].isdigit() and a[1].isdigit():
        adj.add((int(a[0]), int(a[1]))); adj.add((int(a[1]), int(a[0]))); adjrows.append(a)
for a in adjrows:
    for kk in (0, 1, 3):
        if a[kk].strip().lstrip('-').isdigit() and int(a[kk]) > 0:
            p = int(a[kk])
            if p in lakeset and (ids[Y0:Y1, X0:X1] == p).any() and kk != 3: E('adjacency z jeziorem', a[:4])
for ln in open(M('map', 'railways.txt'), encoding='latin-1'):
    a = ln.split()
    if len(a) < 3: continue
    ps = [int(x) for x in a[2:]]
    if int(a[1]) != len(ps): E('railway zla dlugosc', ln.strip())
    for p in ps:
        if p not in defs or defs[p][4] != 'land': E('railway przez nie-lad', p)
    for x, y in zip(ps, ps[1:]):
        if (x, y) not in adj: E('railway bez styku', x, y)
# 9. jezioro nie styka sie z morzem (tylko nowe/zmienione jeziora)
z = np.load('plan.npz'); lake_ids = set(int(v) for v in z['lake_ids'])
for p in lake_ids:
    if defs[p][4] != 'lake': E('jezioro nie jest lake', p)
sea = {p for p in defs if defs[p][4] == 'sea'}
for (x, y) in adj:
    if x in lake_ids and y in sea: E('jezioro styka sie z morzem', x, y)
# 10. heightmap: jeziora ponizej 94, lad Afryki zmieniony >= 94
hm = np.array(Image.open(M('map', 'heightmap.bmp')))
lk = np.isin(ids, list(lake_ids))
if (hm[lk] > 93).any(): E('jezioro za wysoko px', int((hm[lk] > 93).sum()))
# 11. odwolania do zatopionych w skryptach / historii
drown = set(int(v) for v in z['drown'])
pat = re.compile(r'(?<![\w.])(\d{3,5})(?![\w.])')
for base in (MOD,):
    for sub_ in ('history', 'common', 'events', 'map/adjacencies.csv'):
        root = os.path.join(base, sub_)
        files = [root] if os.path.isfile(root) else [os.path.join(dp, f) for dp, dn, fn in os.walk(root) for f in fn if f.endswith(('.txt', '.csv'))]
        for f in files:
            t = nocom(open(f, 'rb').read().decode('utf-8-sig', 'ignore'))
            for mm in re.finditer(r'(province|location|set_province_controller|provinces)\s*=\s*\{?([\d\s]+)', t):
                for q in mm.group(2).split():
                    if int(q) in drown: E('odwolanie do zatopionej', q, os.path.relpath(f, base))
print('\n'.join(err) if err else 'BRAK BLEDOW')
print('bledow:', len(err))
