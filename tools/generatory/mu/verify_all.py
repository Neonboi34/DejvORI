"""Kontrola calej mapy po Mu, tylko z plikow moda (bez planu)."""
import os, re
import numpy as np
from collections import Counter, defaultdict
from common import *
from nd import flood
M = lambda *p: os.path.join(MOD, *p)
img, ids, defs = load_map(); H, W = ids.shape
st = load_states()
mu_states = [s for s, d in st.items() if d['owner'] in MU_TAGS]
mu = {p for s in mu_states for p in st[s]['prov']}
err = []
def E(*a): err.append(' '.join(map(str, a)))
ks = sorted(defs)
if ks != list(range(ks[0], ks[-1] + 1)): E('dziury w id')
for c, n in Counter(tuple(d[1:4]) for d in defs.values()).items():
    if n > 1: E('kolor zdublowany', c)
order = np.argsort(ids.ravel()); vals = ids.ravel()[order]
uv, starts = np.unique(vals, return_index=True); ends = np.r_[starts[1:], len(vals)]
pxs = {}
for p, s0, e0 in zip(uv, starts, ends):
    yy, xx = np.divmod(order[s0:e0], W); pxs[int(p)] = (yy, xx)
for p in ks:
    if p and p not in pxs: E('bez pikseli', p)
for p, (yy, xx) in pxs.items():
    if xx.max() - xx.min() > 1500: E('za szeroka prowincja', p)
A = np.concatenate([ids[:-1].ravel(), ids[:, :-1].ravel(), ids[:, -1]]); B = np.concatenate([ids[1:].ravel(), ids[:, 1:].ravel(), ids[:, 0]])
k = A != B; adj = set(zip(A[k].tolist(), B[k].tolist())); adj |= {(b, a) for a, b in adj}
nbr = defaultdict(set)
for a, b in adj: nbr[a].add(b)
touch = {q for p in mu for q in nbr[p]} | mu
for p in touch:
    yy, xx = pxs[p]
    if xx.max() - xx.min() > 1500: continue
    y0, x0 = yy.min(), xx.min(); m = np.zeros((yy.max() - y0 + 1, xx.max() - x0 + 1), bool); m[yy - y0, xx - x0] = True
    if flood(m, (yy[0] - y0, xx[0] - x0)).sum() != len(yy): E('niespojna', p, defs[p][4])
X0, w = 4900, 2450; XS = (X0 + np.arange(w)) % W; win = ids[600:1900][:, XS]
a, b, c, d = win[:-1, :-1], win[:-1, 1:], win[1:, :-1], win[1:, 1:]
for y, x in np.argwhere((a != b) & (a != c) & (a != d) & (b != c) & (b != d) & (c != d))[:20]: E('X-crossing', XS[x], 600 + y)
sea = {p for p in defs if defs[p][4] == 'sea'}
for p in mu:
    if defs[p][4] != 'land': E('MUU nie lad', p)
    if (defs[p][5] == 'true') != any(q in sea for q in nbr[p]): E('coastal', p)
p2s = defaultdict(list)
for s, dd in st.items():
    for p in dd['prov']: p2s[p].append(s)
for p in mu:
    if len(p2s[p]) != 1: E('w wielu stanach', p, p2s[p])
for s in mu_states:
    xs = np.concatenate([pxs[p][1] for p in st[s]['prov']])
    if (xs < 300).any() and (xs > 5300).any(): E('stan przez szew', s)
reg = defaultdict(list); naval = {}
for f in os.listdir(M('map', 'strategicregions')):
    t = nocom(open(M('map', 'strategicregions', f), 'rb').read().decode('utf-8-sig'))
    for p in re.search(r'provinces\s*=\s*\{([^}]*)\}', t).group(1).split(): reg[int(p)].append(f)
    naval[f] = 'naval_terrain' in t
for p in ks:
    if p and len(reg.get(p, [])) != 1: E('regiony', p, reg.get(p))
for s in mu_states:
    if len({reg[p][0] for p in st[s]['prov']}) > 1: E('stan w wielu regionach', s)
rp = defaultdict(list)
for p, fs in reg.items(): rp[fs[0]].append(p)
for f, ps in rp.items():
    if naval[f] and not any(q in sea for q in ps): E('naval_terrain bez morza', f)
us = defaultdict(list)
for ln in open(M('map', 'unitstacks.txt'), encoding='latin-1'):
    a_ = ln.strip().split(';')
    if len(a_) == 7 and a_[0].isdigit(): us[int(a_[0])].append(a_)
for p in mu:
    if not us[p]: E('brak unitstacks', p)
    for a_ in us[p]:
        if ids[int(round(H - 1 - float(a_[4]))), int(round(float(a_[2]))) % W] != p: E('unitstack poza', p); break
port = Counter()
for ln in open(M('map', 'buildings.txt'), encoding='latin-1'):
    a_ = ln.strip().split(';')
    if len(a_) != 7 or not a_[0].isdigit() or int(a_[0]) not in mu_states: continue
    s = int(a_[0]); q = ids[int(round(H - 1 - float(a_[4]))), int(round(float(a_[2]))) % W]
    if a_[1] == 'naval_base_spawn':
        port[q] += 1
        if int(a_[6]) not in sea or int(a_[6]) not in nbr[q] or q not in st[s]['prov']: E('zly port', ln.strip())
    elif a_[1] == 'floating_harbor':
        if int(a_[6]) not in st[s]['prov'] or q not in sea: E('zly floating_harbor', ln.strip())
    elif q not in st[s]['prov']: E('budynek poza stanem', ln.strip())
for p in mu:
    if defs[p][5] == 'true' and not port[p]: E('coastal bez portu (CRASH)', p)
for ln in open(M('map', 'supply_nodes.txt'), encoding='latin-1'):
    a_ = ln.split()
    if len(a_) == 2 and (int(a_[1]) not in defs or defs[int(a_[1])][4] != 'land'): E('supply node', a_[1])
for ln in open(M('map', 'railways.txt'), encoding='latin-1'):
    a_ = ln.split()
    if len(a_) < 3: continue
    ps = [int(x) for x in a_[2:]]
    if int(a_[1]) != len(ps): E('kolej dlugosc', ln.strip())
    if any(p in mu for p in ps):
        for x, y in zip(ps, ps[1:]):
            if (x, y) not in adj: E('kolej bez styku', x, y)
for row in open(M('map', 'adjacencies.csv'), encoding='latin-1'):
    a_ = row.split(';')
    if len(a_) > 3 and a_[0].isdigit() and a_[1].isdigit():
        f_, t_ = int(a_[0]), int(a_[1])
        if f_ not in defs or t_ not in defs: E('adjacency do nieistniejacej', row.strip()); continue
        if a_[2] == 'sea' and a_[3].strip().isdigit() and int(a_[3]) not in sea: E('adjacency przez nie-morze', row.strip())
for f in os.listdir(M('history', 'units')):
    t = nocom(open(M('history', 'units', f), 'rb').read().decode('utf-8-sig', 'ignore'))
    for p in re.findall(r'location\s*=\s*(\d+)', t):
        if int(p) not in defs: E('jednostka w nieistniejacej', f, p)
t = open(M('history', 'units', 'MUU_2026.txt'), encoding='utf-8').read()
for p in re.findall(r'location\s*=\s*(\d+)', t):
    if int(p) not in mu: E('dywizja MUU poza Mu', p)
print('\n'.join(err) if err else 'BRAK BLEDOW'); print('bledow', len(err))
