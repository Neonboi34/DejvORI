"""Mu, krok 4: regiony, stany, unitstacks, budynki, zaopatrzenie, kolej, nazwy. Uzycie: mu4_data.py"""
import os, re, json
import numpy as np
from collections import defaultdict, deque, Counter
from common import *
from nd import erode
from bmpraw import Bmp
M = lambda *p: os.path.join(MOD, *p)
z = np.load('mu1.npz'); new = z['new']; LAND = z['LAND']; X0, Y0 = [int(v) for v in z['off']]
j1 = json.load(open('mu1.json')); j2 = json.load(open('mu2.json'))
ABS = j1['ABS']; abs_prov = set(j1['abs_prov']); full_sea = set(j1['full_sea'])
mu_ids = j1['mu_ids']; mus = set(mu_ids)
states = j2['states']; coastal = set(j2['coastal']); preg = {int(k): v for k, v in j2['preg'].items()}
adj = {int(k): set(v) for k, v in j2['adj'].items()}
h, w = new.shape; W, H = 5632, 2048
hm = Bmp(M('map', 'heightmap.bmp')).pixels()
st = load_states()
rng = np.random.default_rng(1932)

def world(y, x):
    gx = (X0 + x) % W; gy = Y0 + y
    return '%.2f;%.2f;%.2f' % (gx, hm[gy, gx] / 10.0, H - 1 - gy)

# piksele prowincji
order = np.argsort(new.ravel()); vals = new.ravel()[order]
uv, starts = np.unique(vals, return_index=True); ends = np.r_[starts[1:], len(vals)]
pix = {}
for p, s0, e0 in zip(uv, starts, ends):
    if int(p) in mus:
        yy, xx = np.divmod(order[s0:e0], w); pix[int(p)] = np.stack([yy, xx], 1)
_inner = {}
def interior(p, k=0):
    if p not in _inner:
        pts = pix[p]; y0, x0 = pts.min(0); y1, x1 = pts.max(0)
        m = np.zeros((y1 - y0 + 3, x1 - x0 + 3), bool); m[pts[:, 0] - y0 + 1, pts[:, 1] - x0 + 1] = True
        last = m
        while True:
            e = erode(last)
            if e.sum() < 6: break
            last = e
        q = np.argwhere(last) - 1 + (y0, x0); c = pts.mean(0)
        _inner[p] = q[np.argsort(((q - c) ** 2).sum(1))]
    q = _inner[p]; y, x = q[(k * 7) % len(q)]
    return int(y), int(x)
# styki lad-morze: (prowincja, morze) -> (piksel ladu, piksel morza)
shore = {}
for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    a = new[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    b = new[max(0, dy):, max(0, dx):][:a.shape[0], :a.shape[1]]
    la = LAND[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    lb = LAND[max(0, dy):, max(0, dx):][:a.shape[0], :a.shape[1]]
    m = la & ~lb
    for y, x in np.argwhere(m)[::3]:
        key = (int(a[y, x]), int(b[y, x]))
        if key not in shore:
            shore[key] = ((int(y + max(0, -dy)), int(x + max(0, -dx))), (int(y + max(0, -dy) + dy), int(x + max(0, -dx) + dx)))
sea_of = defaultdict(list)
for (p, s), v in shore.items():
    if p in mus: sea_of[p].append(s)

# ---------- 1. regiony
rdir = M('map', 'strategicregions'); rfiles = {}
for f in os.listdir(rdir): rfiles[f] = open(os.path.join(rdir, f), 'rb').read()
def provlist(raw):
    t = raw.decode('utf-8-sig'); m = re.search(r'provinces\s*=\s*\{([^}]*)\}', t)
    return t, m
want = defaultdict(list)
for p in mu_ids: want[preg[p]].append(p)
for f, raw in rfiles.items():
    t, m = provlist(raw)
    body = m.group(1); lines = body.split('\n'); ch = False
    for i, l in enumerate(lines):
        code, sep, com = l.partition('#')
        toks = code.split(); keep = [x for x in toks if not (int(x) in mus and preg[int(x)] != f)]
        if len(keep) != len(toks):
            lines[i] = (' '.join(keep) + ' ' if keep else '') + sep + com if sep else ' '.join(keep) + ' '; ch = True
    have = set(int(x) for l in lines for x in l.partition('#')[0].split())
    add = [p for p in want.get(f, []) if p not in have]
    body = '\n'.join(lines)
    if add: body = '\n\t\t' + ' '.join(map(str, add)) + ' ' + body; ch = True
    if ch:
        t = t[:m.start(1)] + body + t[m.end(1):]
        rem = [int(x) for l in body.split('\n') for x in l.partition('#')[0].split()]
        if not rem: raise SystemExit('pusty region ' + f)
        rfiles[f] = (b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'') + t.encode('utf-8')
        open(os.path.join(rdir, f), 'wb').write(rfiles[f])
print('regiony zmienione:', sum(1 for f in rfiles if rfiles[f] != open(os.path.join(rdir, f), 'rb').read()) or 'zapisane')

# ---------- 2. stany
names = []
cats = {}
RES = ['steel', 'aluminium', 'oil', 'rubber', 'tungsten', 'chromium']
for s in states:
    sid = s['id']; cap = s['capital']
    res = ''
    if rng.random() < 0.55:
        rr = rng.choice(RES, size=int(rng.integers(1, 3)), replace=False)
        res = '\tresources={\n' + ''.join('\t\t%s=%d\n' % (r, int(rng.integers(4, 30))) for r in rr) + '\t}\n'
    b = ['\t\t\tinfrastructure = %d' % s['infra']]
    if cap: b += ['\t\t\tindustrial_complex = 6', '\t\t\tarms_factory = 4', '\t\t\tair_base = 4']
    elif rng.random() < 0.5: b += ['\t\t\tindustrial_complex = %d' % int(rng.integers(1, 3))]
    if s['coastal'] and (cap or rng.random() < 0.4):
        cp = [p for p in s['prov'] if p in coastal]
        if cp: b += ['\t\t\t%d = {\n\t\t\t\tnaval_base = %d\n\t\t\t}' % (cp[0], 3 if cap else 1)]
    txt = ('state={\n\tid=%d\n\tname="STATE_%d" # Mu: %s\n\tmanpower = %d\n%s\tstate_category = %s\n\n\thistory={\n'
           '\t\towner = MUU\n\t\tadd_core_of = MUU\n\t\tvictory_points = {\n\t\t\t%d %d\n\t\t}\n\t\tbuildings = {\n%s\n\t\t}\n\t}\n\n'
           '\tprovinces={\n\t\t%s \n\t}\n\n\tlocal_supplies=0.0\n}\n') % (
        sid, sid, s['name'], s['manpower'], res, s['category'], s['vp'], s['vpval'], '\n'.join(b), ' '.join(map(str, s['prov'])))
    fn = '%d-Mu %s.txt' % (sid, s['name'])
    open(M('history', 'states', fn), 'wb').write(txt.encode('utf-8'))
    names.append((sid, s['name'], s['vp'], s['vpname']))
# wchloniete stany: nowy plik historii z zachowanym id, nazwa, manpower, zasobami, VP, prowincjami
for s in ABS:
    d = st[s]; t = d['raw'].decode('utf-8-sig')
    tn = nocom(t)
    mp = re.search(r'manpower\s*=\s*(\d+)', tn).group(1)
    rs = re.search(r'resources\s*=\s*\{[^}]*\}', tn)
    vps = re.findall(r'victory_points\s*=\s*\{\s*(\d+)\s+([\d.]+)\s*\}', tn)
    cat = re.search(r'state_category\s*=\s*(\w+)', tn).group(1)
    if cat == 'small_island': cat = 'rural'
    ls = re.search(r'local_supplies\s*=\s*([\d.]+)', tn)
    infra = re.search(r'infrastructure\s*=\s*(\d+)', tn)
    air = re.search(r'air_base\s*=\s*(\d+)', tn)
    b = ['\t\t\tinfrastructure = %s' % (infra.group(1) if infra else '2')]
    if air: b.append('\t\t\tair_base = %s' % air.group(1))
    # porty tylko w prowincjach, ktore nadal maja morze
    for pv, blk in re.findall(r'(?<![\w.])(\d+)\s*=\s*\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}', tn[tn.find('buildings'):] if 'buildings' in tn else ''):
        nb = re.search(r'naval_base\s*=\s*(\d+)', blk)
        if nb and int(pv) in coastal: b.append('\t\t\t%s = {\n\t\t\t\tnaval_base = %s\n\t\t\t}' % (pv, nb.group(1)))
    vtxt = ''.join('\t\tvictory_points = {\n\t\t\t%s %s\n\t\t}\n' % v for v in vps)
    txt = ('state={\n\tid=%d\n\tname="STATE_%d"\n\tmanpower = %s\n%s\tstate_category = %s\n\n\thistory={\n'
           '\t\towner = MUU\n\t\tadd_core_of = MUU\n%s\t\tbuildings = {\n%s\n\t\t}\n\t}\n\n\tprovinces={\n\t\t%s \n\t}\n\n\tlocal_supplies=%s\n}\n') % (
        s, s, mp, ('\t' + rs.group(0) + '\n') if rs else '', cat, vtxt, '\n'.join(b), ' '.join(map(str, d['prov'])), ls.group(1) if ls else '0.0')
    data = txt.encode('utf-8')
    if d['raw'].startswith(b'\xef\xbb\xbf'): data = b'\xef\xbb\xbf' + data
    open(M('history', 'states', d['file']), 'wb').write(data)
json.dump(names, open('mu_names.json', 'w'))
print('stany: nowe', len(states), 'wchloniete', len(ABS))

# ---------- 3. unitstacks
TYPES = [0, 1, 2, 3, 4, 5, 9, 10, 21, 22, 23, 24, 25, 26, 38]
us = open(M('map', 'unitstacks.txt'), 'rb').read().decode('latin-1').split('\r\n')
out = [ln for ln in us if not (ln.split(';')[0].isdigit() and int(ln.split(';')[0]) in mus)]
tail = out and out[-1] == ''
if tail: out.pop()
for p in mu_ids:
    for i, t in enumerate(TYPES):
        y, x = interior(p, i)
        out.append('%d;%d;%s;%.2f;0.30' % (p, t, world(y, x), float(rng.uniform(-3.14, 3.14)) if t not in (0, 21) else 0.0))
if tail: out.append('')
open(M('map', 'unitstacks.txt'), 'wb').write('\r\n'.join(out).encode('latin-1'))
print('unitstacks dla', len(mu_ids))

# ---------- 4. budynki
SINGLE = [('arms_factory', 6), ('industrial_complex', 6), ('air_base', 1), ('anti_air_building', 3), ('synthetic_refinery', 1),
          ('nuclear_reactor_spawn', 1), ('rocket_site_spawn', 1), ('radar_station', 1), ('fuel_silo', 1), ('stronghold_network', 1)]
abs_in = [s for s in ABS if any(p in mus for p in st[s]['prov'])]
print('wchloniete bez ladu Mu (wyspy daleko):', [s for s in ABS if s not in abs_in])
mu_states = [(s['id'], s['prov'], s['vp']) for s in states] + [(s, st[s]['prov'], None) for s in abs_in]
skip = set(abs_in) | {s['id'] for s in states}
bl = open(M('map', 'buildings.txt'), 'rb').read().decode('latin-1').split('\r\n')
out = [ln for ln in bl if not (ln.split(';')[0].isdigit() and int(ln.split(';')[0]) in skip)]
tail = out and out[-1] == ''
if tail: out.pop()
nb = 0
def add(sid, kind, y, x, rot, last):
    global nb
    out.append('%d;%s;%s;%.2f;%s' % (sid, kind, world(y, x), rot, last)); nb += 1
for sid, prov, vp in mu_states:
    lp = [p for p in prov if p in mus]
    big = sorted(lp, key=lambda p: -len(pix[p]))
    for kind, n in SINGLE:
        for i in range(n):
            p = big[i % len(big)]; y, x = interior(p, 3 + i + len(kind))
            add(sid, kind, y, x, rng.uniform(0, 6.28), '0')
    for p in lp:
        for k, kind in enumerate(('bunker', 'supply_node', 'special_project_facility_spawn')):
            y, x = interior(p, 20 + k); add(sid, kind, y, x, rng.uniform(0, 6.28), '0')
    cst = [p for p in lp if p in coastal and sea_of.get(p)]
    for i, p in enumerate(cst):
        s = sea_of[p][0]; (ly, lx), (sy, sx) = shore[(p, s)]
        add(sid, 'naval_base_spawn', ly, lx, rng.uniform(-3.14, 3.14), str(s))
        add(sid, 'coastal_bunker', ly, lx, rng.uniform(-3.14, 3.14), '0')
        add(sid, 'floating_harbor', sy, sx, rng.uniform(-3.14, 3.14), str(p))
        add(sid, 'naval_supply_hub', ly, lx, rng.uniform(-3.14, 3.14), '0')
        if i == 0:
            add(sid, 'dockyard', ly, lx, rng.uniform(-3.14, 3.14), '0')
            add(sid, 'naval_headquarters', ly, lx, rng.uniform(-3.14, 3.14), '0')
if tail: out.append('')
open(M('map', 'buildings.txt'), 'wb').write('\r\n'.join(out).encode('latin-1'))
print('budynki dodane', nb)

# ---------- 5. zaopatrzenie i kolej
sn = open(M('map', 'supply_nodes.txt'), 'rb').read().decode('latin-1'); eol = '\r\n' if '\r\n' in sn else '\n'
have = {int(l.split()[1]) for l in sn.split(eol) if len(l.split()) == 2}
hubs = []
for s in states: hubs.append((s['id'], s['vp'], s['prov']))
for s in abs_in:
    vps = [int(v) for v in re.findall(r'victory_points\s*=\s*\{\s*(\d+)', nocom(st[s]['raw'].decode('utf-8-sig')))]
    lp = st[s]['prov']; hub = next((v for v in vps if v in mus), None) or next(p for p in lp if p in mus)
    if any(p in mus for p in lp): hubs.append((s, hub, lp))
add_n = [hp for _, hp, _ in hubs if hp not in have]
sn = sn.rstrip(eol) + eol + eol.join('1 %d ' % p for p in add_n) + eol
open(M('map', 'supply_nodes.txt'), 'wb').write(sn.encode('latin-1'))
# MST stanow po sasiedztwie, sciezka BFS miedzy wezlami
sof = {p: sid for sid, _, lp in hubs for p in lp}
sadj = defaultdict(set)
for p in mu_ids:
    for q in adj.get(p, ()):
        if p in sof and q in sof and sof[p] != sof[q]: sadj[sof[p]].add(sof[q])
hub = {sid: hp for sid, hp, _ in hubs}
cent = {int(k): v for k, v in j2['cent'].items()}
def d2(a, b): return (cent[hub[a]][0] - cent[hub[b]][0]) ** 2 + (cent[hub[a]][1] - cent[hub[b]][1]) ** 2
inT = {states[[s['capital'] for s in states].index(True)]['id']}; edges = []
import heapq
pq = [(d2(a, b), a, b) for a in inT for b in sadj[next(iter(inT))]]; heapq.heapify(pq)
while pq:
    d, a, b = heapq.heappop(pq)
    if b in inT: continue
    inT.add(b); edges.append((a, b))
    for c in sadj[b]:
        if c not in inT: heapq.heappush(pq, (d2(b, c), b, c))
def path(a, b):
    allowed = set(p for sid, _, lp in hubs if sid in (a, b) for p in lp)
    s, t = hub[a], hub[b]; prev = {s: None}; q = deque([s])
    while q:
        x = q.popleft()
        if x == t: break
        for y in adj.get(x, ()):
            if y in allowed and y not in prev: prev[y] = x; q.append(y)
    if t not in prev: return None
    pth = [t]
    while prev[pth[-1]] is not None: pth.append(prev[pth[-1]])
    return pth[::-1]
rw = open(M('map', 'railways.txt'), 'rb').read().decode('latin-1'); eol2 = '\r\n' if '\r\n' in rw else '\n'
lines = []
for a, b in edges:
    pth = path(a, b)
    if pth and len(pth) >= 2: lines.append('1 %d %s ' % (len(pth), ' '.join(map(str, pth))))
rw = rw.rstrip(eol2) + eol2 + eol2.join(lines) + eol2
open(M('map', 'railways.txt'), 'wb').write(rw.encode('latin-1'))
print('wezly zaopatrzenia +%d, linie kolejowe +%d, stany w sieci %d/%d' % (len(add_n), len(lines), len(inT), len(hubs)))
