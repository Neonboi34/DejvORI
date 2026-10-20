"""Kontrola mapy po Mu (cala mapa + okno Mu)."""
import os, re, json
import numpy as np
from collections import Counter, defaultdict
from common import *
from nd import flood
M = lambda *p: os.path.join(MOD, *p)
img, ids, defs = load_map(); H, W = ids.shape
j1 = json.load(open('mu1.json')); mus = set(j1['mu_ids'])
err = []
def E(*a): err.append(' '.join(map(str, a)))
ks = sorted(defs)
if ks != list(range(ks[0], ks[-1] + 1)): E('dziury w id')
for c, n in Counter(tuple(d[1:4]) for d in defs.values()).items():
    if n > 1: E('kolor zdublowany', c)
if (ids < 0).any(): E('piksele bez definicji', int((ids < 0).sum()))
cnt = Counter(ids.ravel().tolist())
for p in ks:
    if p and cnt.get(p, 0) == 0: E('prowincja bez pikseli', p)
# okno Mu w ukladzie rolowanym
z = np.load('mu1.npz'); X0, Y0 = [int(v) for v in z['off']]; h, w = z['new'].shape
XS = (X0 + np.arange(w)) % W
win = ids[Y0:Y0 + h][:, XS]
if not (win == z['new']).all(): E('okno rozni sie od planu', int((win != z['new']).sum()))
a, b, c, d = win[:-1, :-1], win[:-1, 1:], win[1:, :-1], win[1:, 1:]
for y, x in np.argwhere((a != b) & (a != c) & (a != d) & (b != c) & (b != d) & (c != d))[:20]: E('X-crossing', XS[x], Y0 + y)
chk = set(int(v) for v in np.unique(win[win != z['R']])) | mus
multi = {p for p in j1['abs_prov'] if ((z['R'] == p) & ~z['LAND']).any()}
for p in chk - multi:
    m = win == p
    if m.sum() != cnt[p]: E('prowincja poza oknem', p); continue
    y, x = np.argwhere(m)[0]
    if flood(m, (y, x)).sum() != m.sum(): E('niespojna', p, defs[p][4])
# typy
for p in mus:
    if defs[p][4] != 'land': E('Mu nie lad', p)
# coastal zgodny z mapa (dla Mu i morz okna)
A = np.concatenate([ids[:-1].ravel(), ids[:, :-1].ravel(), ids[:, -1]]); B = np.concatenate([ids[1:].ravel(), ids[:, 1:].ravel(), ids[:, 0]])
k = A != B; adj = set(zip(A[k].tolist(), B[k].tolist())); adj |= {(b, a) for a, b in adj}
nbr = defaultdict(set)
for a_, b_ in adj: nbr[a_].add(b_)
for p in mus:
    real = any(defs[q][4] == 'sea' for q in nbr[p])
    if real != (defs[p][5] == 'true'): E('coastal niezgodny', p, defs[p][5], real)
# stany
st = load_states(); p2s = defaultdict(list)
for s, dd in st.items():
    for p in dd['prov']: p2s[p].append(s)
for p in mus:
    if len(p2s.get(p, [])) != 1: E('Mu prowincja w stanach:', p, p2s.get(p))
for p, ss in p2s.items():
    if p in defs and defs[p][4] == 'sea': E('morze w stanie', p, ss)
tags = set()
for f in os.listdir(M('common', 'country_tags')) + os.listdir(os.path.join(GAME, 'common', 'country_tags')):
    pass
for base in (GAME, MOD):
    dd = os.path.join(base, 'common', 'country_tags')
    for f in os.listdir(dd):
        tags |= set(re.findall(r'^\s*([A-Z0-9]{3})\s*=', open(os.path.join(dd, f), encoding='utf-8-sig', errors='ignore').read(), re.M))
for s, dd in st.items():
    if dd['owner'] and dd['owner'] not in tags: E('owner bez tagu', s, dd['owner'])
    for v in dd['vps']:
        if v not in dd['prov'] and any(p in mus for p in dd['prov']): E('VP poza stanem', s, v)
    t = nocom(dd['raw'].decode('utf-8-sig', 'ignore'))
    if any(p in mus for p in dd['prov']):
        for pv, blk in re.findall(r'(?<![\w.])(\d+)\s*=\s*\{([^{}]*)\}', t):
            if 'naval_base' in blk and int(pv) in defs and defs[int(pv)][5] != 'true': E('port w nieprzybrzeznej', s, pv)
# regiony
reg = defaultdict(list); naval = {}
for f in os.listdir(M('map', 'strategicregions')):
    t = nocom(open(M('map', 'strategicregions', f), 'rb').read().decode('utf-8-sig'))
    for p in re.search(r'provinces\s*=\s*\{([^}]*)\}', t).group(1).split(): reg[int(p)].append(f)
    naval[f] = 'naval_terrain' in t
for p in ks:
    if p and len(reg.get(p, [])) != 1: E('regiony prowincji', p, reg.get(p))
for s, dd in st.items():
    rs = {reg[p][0] for p in dd['prov'] if p in reg}
    if len(rs) > 1: E('stan w wielu regionach', s, rs)
rp = defaultdict(list)
for p, fs in reg.items(): rp[fs[0]].append(p)
for f, ps in rp.items():
    if naval[f] and not any(defs[p][4] == 'sea' for p in ps): E('region z naval_terrain bez morza', f)
# unitstacks
us = defaultdict(list)
for ln in open(M('map', 'unitstacks.txt'), encoding='latin-1'):
    a_ = ln.strip().split(';')
    if len(a_) == 7 and a_[0].isdigit(): us[int(a_[0])].append(a_)
bad = 0
for p in mus:
    if not us.get(p): E('brak unitstacks', p); continue
    for a_ in us[p]:
        gx, gy = int(round(float(a_[2]))) % W, int(round(H - 1 - float(a_[4])))
        if ids[gy, gx] != p: bad += 1
if bad: E('unitstacks Mu poza prowincja', bad)
for p in j1['full_sea']:
    for a_ in us.get(p, []):
        if int(a_[1]) in (6, 7, 8, 11, 12, 13): E('morskie unitstacks na ladzie', p); break
# budynki
nb = 0
for ln in open(M('map', 'buildings.txt'), encoding='latin-1'):
    a_ = ln.strip().split(';')
    if len(a_) != 7 or not a_[0].isdigit(): continue
    s = int(a_[0])
    if s not in st: E('budynek dla brakujacego stanu', ln.strip()); continue
    if not any(p in mus for p in st[s]['prov']): continue
    gx, gy = int(round(float(a_[2]))) % W, int(round(H - 1 - float(a_[4])))
    p = ids[gy, gx]
    if a_[1] == 'naval_base_spawn':
        sea = int(a_[6])
        if defs[sea][4] != 'sea' or sea not in nbr[p]: E('naval_base_spawn zly', ln.strip(), p)
    elif a_[1] == 'floating_harbor':
        q = int(a_[6])
        if defs[q][5] != 'true' or q not in st[s]['prov']: E('floating_harbor zly', ln.strip())
    elif defs[p][4] != 'land' or s not in p2s.get(p, []):
        nb += 1
        if nb < 5: E('budynek poza stanem', ln.strip(), p)
if nb: E('budynkow poza stanem', nb)
# zaopatrzenie / kolej
for ln in open(M('map', 'supply_nodes.txt'), encoding='latin-1'):
    a_ = ln.split()
    if len(a_) == 2 and defs[int(a_[1])][4] != 'land': E('supply node nie na ladzie', a_[1])
for ln in open(M('map', 'railways.txt'), encoding='latin-1'):
    a_ = ln.split()
    if len(a_) < 3: continue
    ps = [int(x) for x in a_[2:]]
    if int(a_[1]) != len(ps): E('kolej zla dlugosc', ln.strip())
    if not any(p in mus for p in ps): continue
    for x, y in zip(ps, ps[1:]):
        if (x, y) not in adj: E('kolej bez styku', x, y)
# odwolania do morz zamienionych w lad
fs = set(j1['full_sea'])
for base in (MOD,):
    for sub in ('history/units', 'map/adjacencies.csv'):
        root = os.path.join(base, sub)
        files = [root] if os.path.isfile(root) else [os.path.join(dp, f) for dp, dn, fn in os.walk(root) for f in fn]
        for f in files:
            t = open(f, 'rb').read().decode('utf-8-sig', 'ignore')
            for p in re.findall(r'location\s*=\s*(\d+)', t) + ([x for row in t.split('\n') for x in row.split(';')[:4]] if f.endswith('.csv') else []):
                if p.strip().isdigit() and int(p) in fs: E('odwolanie do zamienionego morza', p, os.path.relpath(f, base))
print('\n'.join(err) if err else 'BRAK BLEDOW'); print('bledow', len(err))
