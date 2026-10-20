"""Mu, krok 1: maska ladu, wchloniete stany i morza, podzial na prowincje. Wynik: mu1.npz + mu1.json"""
import os, re, json, heapq
import numpy as np
from collections import deque, Counter
from common import *
from nd import flood, dilate, erode

W = 5632
ids = np.load('ids0.npy'); H = ids.shape[0]
defs = {}
for ln in open(os.path.join(MOD, 'map', 'definition.csv'), encoding='latin-1'):
    a = ln.strip().split(';')
    if len(a) >= 8 and a[0].isdigit(): defs[int(a[0])] = a
typ = lambda p: defs[p][4]
st = load_states(); p2s = {p: s for s, d in st.items() for p in d['prov']}
tot = dict(zip(*[v.tolist() for v in np.unique(ids, return_counts=True)]))

Y0, Y1, X0, X1 = 700, 1850, 4950, 7250          # okno w ukladzie rolowanym
R = np.concatenate([ids, ids], 1)[Y0:Y1, X0:X1].copy()
h, w = R.shape
for p in np.unique(R):                             # zadna prowincja nie moze byc w oknie dwa razy
    assert (R == p).sum() <= tot[p]
MU = np.load('MU_roll.npy')[Y0:Y1, X0:X1].copy()
BAND = np.load('BAND_roll.npy')[Y0:Y1, X0:X1].copy()

def comps(mask):
    seen = np.zeros_like(mask); out = []
    for y, x in np.argwhere(mask):
        if not seen[y, x]:
            c = flood(mask, (y, x)); seen |= c; out.append(c)
    return out
def grow(m, n):
    for _ in range(n): m = dilate(m)
    return m

# czyszczenie maski: jedna glowna skladowa, bez dziur, bez wypustek 1 px
MU = erode(dilate(MU)); MU = dilate(erode(MU))
_c = comps(MU); MU = max(_c, key=lambda c: c.sum()); print('skladowych maski', len(_c), 'glowna', int(MU.sum()))
_bg = np.zeros_like(MU); _bg[0] = _bg[-1] = True; _bg[:, 0] = _bg[:, -1] = True
_out = np.zeros_like(MU)
for y, x in np.argwhere(_bg & ~MU):
    if not _out[y, x]: _out |= flood(~MU, (y, x))
MU = ~_out
BAND &= MU
# --- 1. wchloniete stany: >=50% prowincji w strefie 5 px od maski
near = grow(MU, 5)
ABS = []
for s in sorted({p2s.get(int(p)) for p in np.unique(R[near]) if typ(int(p)) == 'land'} - {None}):
    ps = st[s]['prov']
    k = sum(1 for p in ps if ((R == p) & near).any())
    if k >= 0.5 * len(ps): ABS.append(s)
abs_prov = {p for s in ABS for p in st[s]['prov']}
print('wchloniete stany:', ABS)
island = np.isin(R, list(abs_prov))
other_land = np.vectorize(lambda p: typ(p) == 'land')(R) & ~island
lakes = np.vectorize(lambda p: typ(p) == 'lake')(R)
MU &= ~grow(other_land | lakes, 5)
_c = comps(MU); MU = max(_c, key=lambda c: c.sum())
MU |= island & grow(MU, 2)                        # wyspy stykajace sie z Mu
# wyspy wchlonietych stanow w calosci nalezace do ladu Mu (nie ruszamy ich pikseli)
LAND = MU | (island & grow(MU, 1))

# --- 2. chronione morza
prot_sea = set()
for base in (MOD, GAME):
    d = os.path.join(base, 'history', 'units')
    for f in os.listdir(d):
        t = nocom(open(os.path.join(d, f), 'rb').read().decode('utf-8-sig', 'ignore'))
        for p in re.findall(r'location\s*=\s*(\d+)', t):
            if int(p) in defs and typ(int(p)) == 'sea': prot_sea.add(int(p))
for row in open(os.path.join(MOD, 'map', 'adjacencies.csv'), encoding='latin-1'):
    a = row.split(';')
    if len(a) > 3 and a[0].isdigit():
        for k in (0, 1, 3):
            if a[k].strip().isdigit() and int(a[k]) in defs and typ(int(a[k])) == 'sea': prot_sea.add(int(a[k]))
for ln in open(os.path.join(MOD, 'map', 'buildings.txt'), encoding='latin-1'):
    a = ln.strip().split(';')
    if len(a) == 7 and a[0].isdigit() and int(a[0]) not in ABS and a[1] == 'naval_base_spawn':
        prot_sea.add(int(a[6]))
for base in (MOD, GAME):
    for sub in ('common', 'events', 'history/countries'):
        root = os.path.join(base, sub)
        if not os.path.isdir(root): continue
        for dp, dn, fn in os.walk(root):
            for f in fn:
                if f.endswith('.txt'):
                    t = nocom(open(os.path.join(dp, f), 'rb').read().decode('utf-8-sig', 'ignore'))
                    for p in re.findall(r'(?:province|location)\s*=\s*(\d+)', t):
                        if int(p) in defs and typ(int(p)) == 'sea': prot_sea.add(int(p))

# --- 3. morza: cale wchloniete albo przyciete
isea = np.vectorize(lambda p: typ(p) == 'sea')(R)
seas = [int(p) for p in np.unique(R[LAND & isea])]
full_sea, part_sea = set(), set()
for p in seas:
    k = int(((R == p) & LAND).sum()); rem = tot[p] - k
    inwin = (R == p).sum() == tot[p]
    if p not in prot_sea and inwin and (k >= 0.6 * tot[p] or rem < 300): full_sea.add(p)
    else: part_sea.add(p)
for p in part_sea:                                  # chronione albo duze: zostaje co najmniej 150 px wody
    rem = (R == p) & ~LAND
    if rem.sum() < 150:
        if p in prot_sea:
            # cofnij lad z tej prowincji wokol jej srodka
            m = R == p; c = np.argwhere(m).mean(0)
            pts = np.argwhere(m); d = ((pts - c) ** 2).sum(1); keep = pts[np.argsort(d)[:200]]
            LAND[tuple(keep.T)] = False
        else:
            part_sea.discard(p); full_sea.add(p)
print('morza: cale', len(full_sea), 'przyciete', len(part_sea), 'chronione dotkniete', len(prot_sea & set(seas)))
new = R.copy()
# reszta calych morz poza ladem -> sasiednie morze (nie cale) albo lad
for p in sorted(full_sea):
    m = (R == p) & ~LAND
    for c in comps(m):
        d = dilate(c) & ~c
        nb = [int(q) for q, l in zip(new[d], LAND[d]) if not l and typ(int(q)) == 'sea' and int(q) not in full_sea and int(q) != p]
        if nb: new[c] = max(set(nb), key=nb.count)
        else: LAND |= c
# przyciete morza: spojnosc reszty
for p in sorted(part_sea):
    m = (new == p) & ~LAND
    cs = comps(m)
    if not cs: raise SystemExit('morze %d zniklo' % p)
    cs.sort(key=lambda c: -c.sum())
    for c in cs[1:]:
        d = dilate(c) & ~c
        nb = [int(q) for q, l in zip(new[d], LAND[d]) if not l and typ(int(q)) == 'sea' and int(q) != p and int(q) not in full_sea]
        if c.sum() < 40 or not nb: LAND |= c
        else: new[c] = max(set(nb), key=nb.count)
# zamkniete zatoki (woda bez polaczenia z oceanem w oknie) -> lad
water = ~LAND & isea
edge = np.zeros_like(water); edge[0] = edge[-1] = True; edge[:, 0] = edge[:, -1] = True
ocean = np.zeros_like(water)
for y, x in np.argwhere(water & edge):
    if not ocean[y, x]: ocean |= flood(water, (y, x))
closed = water & ~ocean
for c in comps(closed):
    if (dilate(c) & (other_land | lakes)).any() or not (dilate(c) & LAND).any(): closed &= ~c
print('zamkniete zatoki px', int(closed.sum())); LAND |= closed
for p in list(part_sea):
    if not ((new == p) & ~LAND).any(): part_sea.discard(p); full_sea.add(p)
LAND &= ~(other_land | lakes)
assert not (LAND & other_land).any()

# --- 4. podzial ladu na prowincje (Dijkstra z szumem, ziarna: wyspy + cale morza + nowe)
rng = np.random.default_rng(1932)
noise = rng.random((h, w))
for _ in range(3):
    noise = (noise + np.roll(noise, 1, 0) + np.roll(noise, -1, 0) + np.roll(noise, 1, 1) + np.roll(noise, -1, 1)) / 5
cost = 1.0 + 3.0 * (noise - noise.min()) / (noise.max() - noise.min())
cost[BAND] *= 1.15
MAXPX_LOW, MAXPX_MNT, RAD = 1700, 2300, 30
def dijkstra(seeds):   # seeds: lista list pikseli
    lab = np.full((h, w), -1, np.int32); dist = np.full((h, w), np.inf)
    pq = []
    for k, px in enumerate(seeds):
        for y, x in px:
            dist[y, x] = 0; lab[y, x] = k; pq.append((0.0, int(y), int(x), k))
    heapq.heapify(pq)
    while pq:
        d, y, x, k = heapq.heappop(pq)
        if d > dist[y, x]: continue
        for ny, nx in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
            if 0 <= ny < h and 0 <= nx < w and LAND[ny, nx]:
                nd_ = d + cost[ny, nx]
                if nd_ < dist[ny, nx]:
                    dist[ny, nx] = nd_; lab[ny, nx] = k; heapq.heappush(pq, (nd_, ny, nx, k))
    return lab, dist
seed_px, seed_id = [], []
for p in sorted(abs_prov):
    m = (R == p) & LAND
    if m.any(): seed_px.append([tuple(v) for v in np.argwhere(m)]); seed_id.append(p)
for p in sorted(full_sea):
    m = (R == p) & LAND
    if not m.any(): raise SystemExit('cale morze %d bez ladu' % p)
    pts = np.argwhere(m); c = pts.mean(0); y, x = pts[np.argmin(((pts - c) ** 2).sum(1))]
    disc = [(int(a), int(b)) for a, b in pts if (a - y) ** 2 + (b - x) ** 2 <= 36]
    seed_px.append(disc); seed_id.append(p)
fixed = len(seed_px)
# siatka ziaren z drganiem; w gorach rzadziej
taken = np.zeros((h, w), bool)
for px in seed_px:
    for y, x in px: taken[max(0, y-14):y+15, max(0, x-14):x+15] = True
G = 38
for gy in range(0, h, G):
    for gx in range(0, w, G):
        y = gy + int(rng.integers(0, G)); x = gx + int(rng.integers(0, G))
        if y < h and x < w and LAND[y, x] and not taken[y, x]:
            if BAND[y, x] and rng.random() < 0.35: continue
            seed_px.append([(y, x)]); seed_id.append(None)
            taken[max(0, y-14):y+15, max(0, x-14):x+15] = True
lab, dist = dijkstra(seed_px)
orphan = LAND & (lab < 0)
for c in comps(orphan):
    ys, xs = np.nonzero(c); print('  sierota', int(c.sum()), 'px w', int(xs.mean()), int(ys.mean()), 'pod spodem', Counter(int(v) for v in R[c]).most_common(2))
    if c.sum() < 40 and not np.isin(R[c], list(abs_prov)).any():
        LAND[c] = False
        d = dilate(c) & ~c
        nb = [int(q) for q, l in zip(new[d], LAND[d]) if not l and typ(int(q)) == 'sea' and int(q) not in full_sea]
        if nb: new[c] = max(set(nb), key=nb.count)
        else: raise SystemExit('sierota bez morza obok')
    else:
        y, x = np.argwhere(c)[0]; seed_px.append([(int(y), int(x))]); seed_id.append(None)
for it in range(8):
    lab, dist = dijkstra(seed_px)
    assert (lab[LAND] >= 0).all()
    sizes = np.bincount(lab[LAND], minlength=len(seed_px))
    mnt = np.bincount(lab[LAND & BAND], minlength=len(seed_px)) > 0.5 * np.maximum(sizes, 1)
    lim = np.where(mnt, MAXPX_MNT, MAXPX_LOW)
    over = np.where(sizes > lim)[0]
    print('przebieg', it, 'prowincji', len(seed_px), 'za duzych', len(over), 'max', sizes.max())
    if not len(over): break
    order = np.argsort(lab[LAND]); labs = lab[LAND][order]; pts = np.argwhere(LAND)[order]; dd = dist[LAND][order]
    starts = np.searchsorted(labs, over); ends = np.searchsorted(labs, over, side='right')
    for k, s0, e0 in zip(over, starts, ends):
        j = s0 + int(np.argmax(dd[s0:e0])); y, x = pts[j]
        seed_px.append([(int(y), int(x))]); seed_id.append(None)
# male nowe (<120 px) bez ziarna stalego wyrzucamy i liczymy jeszcze raz
lab, dist = dijkstra(seed_px)
sizes = np.bincount(lab[LAND], minlength=len(seed_px))
keep = [k for k in range(len(seed_px)) if k < fixed or sizes[k] >= 120]
seed_px = [seed_px[k] for k in keep]; seed_id = [seed_id[k] for k in keep]
# male nowe kawalki doklejamy, wszystko spojne
lab, dist = dijkstra(seed_px)
NEXT = max(defs) + 1
pid = []
for k, sid in enumerate(seed_id):
    if sid is None: pid.append(NEXT); NEXT += 1
    else: pid.append(sid)
pid = np.array(pid)
new[LAND] = pid[lab[LAND]]
mu_ids = sorted(set(int(v) for v in np.unique(new[LAND])))
multi = {p for p in abs_prov if ((R == p) & ~LAND).any()}
for p in mu_ids:
    if p in multi: continue
    cs = comps(new == p)
    if len(cs) > 1:
        cs.sort(key=lambda c: -c.sum())
        for c in cs[1:]:
            d = dilate(c) & ~c & LAND
            nb = [int(q) for q in new[d] if int(q) != p]
            new[c] = max(set(nb), key=nb.count)
# X-crossing i spojnosc, na zmiane az do skutku
def fix_frag(p):
    cs = comps(new == p)
    if len(cs) <= 1: return 0
    cs.sort(key=lambda c: -c.sum())
    for c in cs[1:]:
        d = dilate(c) & ~c
        same = [int(q) for q, l in zip(new[d], LAND[d]) if l == bool(LAND[tuple(np.argwhere(c)[0])]) and int(q) != p]
        nb = same or [int(q) for q in new[d] if int(q) != p]
        new[c] = max(set(nb), key=nb.count)
    return 1
for rnd in range(20):
    a_, b_, c_, d_ = new[:-1, :-1], new[:-1, 1:], new[1:, :-1], new[1:, 1:]
    pts = np.argwhere((a_ != b_) & (a_ != c_) & (a_ != d_) & (b_ != c_) & (b_ != d_) & (c_ != d_))
    touched = set()
    for y, x in pts:
        cell = [(y, x), (y, x+1), (y+1, x), (y+1, x+1)]
        cand = [q for q in cell if LAND[q] and int(new[q]) not in abs_prov] or cell
        q = cand[0]; others = [new[r] for r in cell if r != q and LAND[r] == LAND[q]] or [new[r] for r in cell if r != q]
        touched |= {int(new[r]) for r in cell}; new[q] = others[0]
    nfr = sum(fix_frag(p) for p in touched - multi)
    print('runda', rnd, 'X', len(pts), 'kawalki', nfr)
    if not len(pts) and not nfr: break
landids = set(int(v) for v in pid)
badsea = ~LAND & np.isin(new, list(landids)) & ~np.isin(R, list(abs_prov))
badland = LAND & ~np.isin(new, list(landids))
assert not badsea.any() and not badland.any(), (int(badsea.sum()), int(badland.sum()))
for p in set(int(v) for v in np.unique(new[(new != R) | LAND])) - multi:
    assert len(comps(new == p)) == 1, ('niespojna', p)
mu_ids = sorted(set(int(v) for v in np.unique(new[LAND])))
newids = [p for p in mu_ids if p not in defs]
assert newids == list(range(max(defs) + 1, max(defs) + 1 + len(newids))), 'dziury w nowych id'
sz = Counter(int(v) for v in new[LAND])
print('prowincje Mu:', len(mu_ids), 'nowe id', newids[0], '-', newids[-1], 'min/med/max px', min(sz.values()), int(np.median(list(sz.values()))), max(sz.values()))
np.savez_compressed('mu1.npz', new=new, R=R, LAND=LAND, BAND=BAND, off=np.array([X0, Y0]))
json.dump({'ABS': ABS, 'abs_prov': sorted(abs_prov), 'full_sea': sorted(full_sea), 'part_sea': sorted(part_sea),
           'mu_ids': mu_ids, 'newids': newids}, open('mu1.json', 'w'))
