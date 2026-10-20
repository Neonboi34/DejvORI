"""Mu: unitstacks, budynki, zaopatrzenie i kolej od nowa dla wszystkich stanow MUU, prosto z mapy."""
import os, re, json, heapq
import numpy as np
from collections import defaultdict, deque, Counter
from common import *
from nd import erode
from bmpraw import Bmp
M = lambda *p: os.path.join(MOD, *p)
W, H = 5632, 2048
rng = np.random.default_rng(88)
img, ids, defs = load_map()
hm = Bmp(M('map', 'heightmap.bmp')).pixels()
st = load_states()
mu_states = sorted(s for s, d in st.items() if d['owner'] in MU_TAGS)
p2s = {p: s for s in mu_states for p in st[s]['prov']}
X0, Y0, w, h = 4900, 650, 2450, 1250
XS = (X0 + np.arange(w)) % W
win = ids[Y0:Y0 + h][:, XS]
def world(y, x):
    gx = int(XS[x]); gy = Y0 + y
    return '%.2f;%.2f;%.2f' % (gx, hm[gy, gx] / 10.0, H - 1 - gy)
order = np.argsort(win.ravel()); vals = win.ravel()[order]
uv, starts = np.unique(vals, return_index=True); ends = np.r_[starts[1:], len(vals)]
pix = {}
for p, s0, e0 in zip(uv, starts, ends):
    if int(p) in p2s:
        yy, xx = np.divmod(order[s0:e0], w); pix[int(p)] = np.stack([yy, xx], 1)
for p in p2s: assert p in pix and len(pix[p]) == int((ids == p).sum()), ('prowincja poza oknem', p)
_inner = {}
def interior(p, k=0):
    if p not in _inner:
        pts = pix[p]; y0, x0 = pts.min(0); y1, x1 = pts.max(0)
        m = np.zeros((y1 - y0 + 3, x1 - x0 + 3), bool); m[pts[:, 0] - y0 + 1, pts[:, 1] - x0 + 1] = True
        last = m
        while True:
            e = erode(last)
            if e.sum() < 4: break
            last = e
        q = np.argwhere(last) - 1 + (y0, x0); c = pts.mean(0)
        _inner[p] = q[np.argsort(((q - c) ** 2).sum(1))]
    q = _inner[p]; y, x = q[(k * 7) % len(q)]
    return int(y), int(x)
# pelny skan brzegu: (lad, morze) -> (piksel ladu, piksel morza)
sea = {p for p in defs if defs[p][4] == 'sea'}
isea = np.isin(win, list(sea)); imu = np.isin(win, list(p2s))
shore = {}
for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    ry0, ry1 = max(0, -dy), h - max(0, dy); rx0, rx1 = max(0, -dx), w - max(0, dx)
    Lm = imu[ry0:ry1, rx0:rx1] & isea[ry0 + dy:ry1 + dy, rx0 + dx:rx1 + dx]
    for y, x in np.argwhere(Lm):
        ly, lx = int(y + ry0), int(x + rx0); sy, sx = ly + dy, lx + dx
        shore.setdefault((int(win[ly, lx]), int(win[sy, sx])), []).append(((ly, lx), (sy, sx)))
sea_of = defaultdict(list)
for (p, s_), v in shore.items(): sea_of[p].append((len(v), s_))
for p in sea_of: sea_of[p].sort(reverse=True)
coast = {p for p in p2s if sea_of.get(p)}
bad = [p for p in p2s if (defs[p][5] == 'true') != (p in coast)]
assert not bad, ('coastal niezgodny', bad[:10])
# ---------- unitstacks
TYPES = [0, 1, 2, 3, 4, 5, 9, 10, 21, 22, 23, 24, 25, 26, 38]
us = open(M('map', 'unitstacks.txt'), 'rb').read().decode('latin-1').split('\r\n')
out = [ln for ln in us if not (ln.split(';')[0].isdigit() and int(ln.split(';')[0]) in p2s)]
tail = out and out[-1] == ''
if tail: out.pop()
for p in sorted(p2s):
    for i, t in enumerate(TYPES):
        y, x = interior(p, i)
        out.append('%d;%d;%s;%.2f;0.30' % (p, t, world(y, x), 0.0 if t in (0, 21) else float(rng.uniform(-3.14, 3.14))))
if tail: out.append('')
open(M('map', 'unitstacks.txt'), 'wb').write('\r\n'.join(out).encode('latin-1'))
# ---------- budynki
SINGLE = [('arms_factory', 6), ('industrial_complex', 6), ('air_base', 1), ('anti_air_building', 3), ('synthetic_refinery', 1),
          ('nuclear_reactor_spawn', 1), ('rocket_site_spawn', 1), ('radar_station', 1), ('fuel_silo', 1), ('stronghold_network', 1)]
bl = open(M('map', 'buildings.txt'), 'rb').read().decode('latin-1').split('\r\n')
out = [ln for ln in bl if not (ln.split(';')[0].isdigit() and int(ln.split(';')[0]) in set(mu_states))]
tail = out and out[-1] == ''
if tail: out.pop()
n = 0
def add(sid, kind, y, x, rot, last):
    global n
    out.append('%d;%s;%s;%.2f;%s' % (sid, kind, world(y, x), rot, last)); n += 1
for sid in mu_states:
    lp = st[sid]['prov']; big = sorted(lp, key=lambda p: -len(pix[p]))
    for kind, cnt in SINGLE:
        for i in range(cnt):
            p = big[i % len(big)]; y, x = interior(p, 3 + i + len(kind)); add(sid, kind, y, x, rng.uniform(0, 6.28), '0')
    for p in lp:
        for k, kind in enumerate(('bunker', 'supply_node', 'special_project_facility_spawn')):
            y, x = interior(p, 20 + k); add(sid, kind, y, x, rng.uniform(0, 6.28), '0')
    first = True
    for p in lp:
        if p not in coast: continue
        cntv, s_ = sea_of[p][0]; v = shore[(p, s_)]; (ly, lx), (sy, sx) = v[len(v) // 2]
        add(sid, 'naval_base_spawn', ly, lx, rng.uniform(-3.14, 3.14), str(s_))
        add(sid, 'coastal_bunker', ly, lx, rng.uniform(-3.14, 3.14), '0')
        add(sid, 'floating_harbor', sy, sx, rng.uniform(-3.14, 3.14), str(p))
        add(sid, 'naval_supply_hub', ly, lx, rng.uniform(-3.14, 3.14), '0')
        if first:
            add(sid, 'dockyard', ly, lx, rng.uniform(-3.14, 3.14), '0')
            add(sid, 'naval_headquarters', ly, lx, rng.uniform(-3.14, 3.14), '0'); first = False
if tail: out.append('')
open(M('map', 'buildings.txt'), 'wb').write('\r\n'.join(out).encode('latin-1'))
# ---------- zaopatrzenie i kolej
A = np.concatenate([win[:-1].ravel(), win[:, :-1].ravel()]); B = np.concatenate([win[1:].ravel(), win[:, 1:].ravel()])
k = A != B; adj = defaultdict(set)
for a1, b1 in set(zip(A[k].tolist(), B[k].tolist())):
    if a1 in p2s and b1 in p2s: adj[a1].add(b1); adj[b1].add(a1)
hub = {}
for sid in mu_states:
    vps = [int(v) for v in re.findall(r'victory_points\s*=\s*\{\s*(\d+)', nocom(st[sid]['raw'].decode('utf-8-sig')))]
    hub[sid] = next((v for v in vps if v in p2s), st[sid]['prov'][0])
sn = open(M('map', 'supply_nodes.txt'), 'rb').read().decode('latin-1'); eol = '\r\n' if '\r\n' in sn else '\n'
keep = [l for l in sn.split(eol) if not (len(l.split()) == 2 and int(l.split()[1]) in p2s)]
while keep and keep[-1] == '': keep.pop()
keep += ['1 %d ' % hub[s] for s in mu_states]
open(M('map', 'supply_nodes.txt'), 'wb').write((eol.join(keep) + eol).encode('latin-1'))
cap = int(re.search(r'capital\s*=\s*(\d+)', open(M('history', 'countries', 'MUU - Mu.txt'), encoding='utf-8').read()).group(1))
cent = {p: pix[p].mean(0) for p in p2s}
sadj = defaultdict(set)
for p in p2s:
    for q in adj[p]:
        if p2s[p] != p2s[q]: sadj[p2s[p]].add(p2s[q])
def d2(a, b): return float(((cent[hub[a]] - cent[hub[b]]) ** 2).sum())
inT = {cap}; edges = []; pq = [(d2(cap, b), cap, b) for b in sadj[cap]]; heapq.heapify(pq)
while pq:
    d, a, b = heapq.heappop(pq)
    if b in inT: continue
    inT.add(b); edges.append((a, b))
    for c in sadj[b]:
        if c not in inT: heapq.heappush(pq, (d2(b, c), b, c))
def path(a, b):
    allowed = set(st[a]['prov']) | set(st[b]['prov'])
    s0, t0 = hub[a], hub[b]; prev = {s0: None}; q = deque([s0])
    while q:
        x = q.popleft()
        if x == t0: break
        for y in adj[x]:
            if y in allowed and y not in prev: prev[y] = x; q.append(y)
    if t0 not in prev: return None
    pth = [t0]
    while prev[pth[-1]] is not None: pth.append(prev[pth[-1]])
    return pth[::-1]
rw = open(M('map', 'railways.txt'), 'rb').read().decode('latin-1'); eol2 = '\r\n' if '\r\n' in rw else '\n'
rl = [l for l in rw.split(eol2) if not (len(l.split()) > 2 and any(int(x) in p2s for x in l.split()[2:]))]
while rl and rl[-1] == '': rl.pop()
nl = 0
for a, b in edges:
    pth = path(a, b)
    if pth and len(pth) >= 2: rl.append('1 %d %s ' % (len(pth), ' '.join(map(str, pth)))); nl += 1
open(M('map', 'railways.txt'), 'wb').write((eol2.join(rl) + eol2).encode('latin-1'))
print('stanow MUU', len(mu_states), 'prowincji', len(p2s), 'przybrzeznych', len(coast), 'budynkow', n, 'linii kolei', nl, 'stany w sieci', len(inT))
