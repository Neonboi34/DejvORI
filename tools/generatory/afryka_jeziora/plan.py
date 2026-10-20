"""Plan zalania Afryki: oblicza nowa mape id w wycinku i zapisuje plan.npz"""
import json, numpy as np
from collections import deque
from common import *
from nd import flood, dilate, erode
img, ids, defs = load_map()
st = load_states()
p2s = {p: s for s, d in st.items() for p in d['prov']}
prot = {int(k): v for k, v in json.load(open('protected.json')).items()}
X0, Y0, X1, Y1 = 2500, 773, 3700, 2021
I = ids[Y0:Y1, X0:X1].copy(); h, w = I.shape
L = np.load('L_raw.npy')[Y0:Y1, X0:X1].copy()
typ = lambda p: defs[p][4] if p in defs else 'sea'
isl = np.vectorize(lambda p: typ(p) == 'land' and defs[p][7] == '5')(I)
issea = np.vectorize(lambda p: typ(p) == 'sea')(I)
iswater = ~np.vectorize(lambda p: typ(p) == 'land')(I)
# bez Katary (juz jest), bez okolic morza (3 px), tylko lad afrykanski
L[875-Y0:965-Y0, 3191-X0:3331-X0] = False
near_sea = issea.copy()
for _ in range(3): near_sea = dilate(near_sea)
L &= isl & ~near_sea
coastal = {p for p in np.unique(I) if p in defs and defs[p][5] == 'true'}
provs = [p for p in np.unique(I[L])]
tot = {p: int(c) for p, c in zip(*np.unique(I, return_counts=True))}
# czy prowincja cala jest w wycinku
for p in provs:
    assert (ids == p).sum() == tot[p], ('poza wycinkiem', p)
def comps0(mask):
    seen = np.zeros_like(mask); out = []
    for y, x in np.argwhere(mask):
        if not seen[y, x]:
            c = flood(mask, (y, x)); seen |= c; out.append(c)
    return out
def plan_once(protect_extra):
    drown, partial = set(), set()
    Lw = L.copy()
    for p in provs:
        m = I == p
        if p in prot or p in protect_extra:
            Lw &= ~m; continue
        sub = (m & Lw).sum(); rem = tot[p] - sub
        if p not in coastal and (sub >= 0.6 * tot[p] or rem < 40):
            drown.add(p)
        elif sub > 0: partial.add(p)
    return drown, partial, Lw
for c in comps0(L):
    if c.sum() < 25: L &= ~c
extra = set()
while True:
    drown, partial, Lw = plan_once(extra)
    bad = []
    for s, d in st.items():
        if d['prov'] and all(p in drown for p in d['prov']):
            bad.append(s)
            extra.add(min(d['prov'], key=lambda p: ((I == p) & L).sum() / tot[p]))
    if not bad: break
    print('stany calkiem pod woda, ratuje:', bad)
lake = Lw.copy()
for p in drown: lake |= I == p
# wysepki ladu zamkniete w jeziorze (mniejsze niz 40 px albo czesc prowincji niechronionej) -> do jeziora
new = I.copy()
def comps(mask):
    seen = np.zeros_like(mask); out = []
    for y, x in np.argwhere(mask):
        if not seen[y, x]:
            c = flood(mask, (y, x)); seen |= c; out.append(c)
    return out
# podzial jeziora na prowincje
LAKE_MAX, RAD = 2500, 38
comp_list = comps(lake)
print('jezior (skladowych):', len(comp_list), [int(c.sum()) for c in comp_list])
lab = np.full((h, w), -1, int)   # id nowej prowincji jeziora
chunks = []  # (klucz, id lub None, skladowa)
def bfs_assign(cm, seeds):
    out = np.full((h, w), -1, int); dist = np.full((h, w), 10**9, int)
    q = deque()
    for k, (y, x) in enumerate(seeds):
        out[y, x] = k; dist[y, x] = 0; q.append((y, x))
    while q:
        y, x = q.popleft()
        for ny, nx in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
            if 0 <= ny < h and 0 <= nx < w and cm[ny, nx] and out[ny, nx] < 0:
                out[ny, nx] = out[y, x]; dist[ny, nx] = dist[y, x] + 1; q.append((ny, nx))
    return out, dist
def interior_pt(m):
    last = m
    while True:
        e = erode(last)
        if not e.any(): break
        last = e
    pts = np.argwhere(last); c = np.argwhere(m).mean(0)
    return tuple(pts[np.argmin(((pts - c) ** 2).sum(1))])
for ci, cm in enumerate(comp_list):
    dr = [p for p in drown if (cm & (I == p)).any()]
    seeds = [interior_pt(I == p) for p in dr]; sid = list(dr)
    if not seeds:
        seeds = [interior_pt(cm)]; sid = [None]
    while True:
        out, dist = bfs_assign(cm, seeds)
        sizes = np.bincount(out[cm], minlength=len(seeds))
        far = np.where(cm, dist, -1)
        if far.max() <= RAD and sizes.max() <= LAKE_MAX: break
        y, x = np.unravel_index(np.argmax(far), far.shape)
        seeds.append((y, x)); sid.append(None)
    for k in range(len(seeds)):
        chunks.append((sid[k], ci, out == k))
print('prowincje jezior:', len(chunks), 'z czego nowe id:', sum(1 for c in chunks if c[0] is None))
# kawalki < 12 px (tylko nowe) doklejane do sasiada
changed = True
while changed:
    changed = False
    for k, (pid, ci, m) in enumerate(chunks):
        if pid is None and m.sum() < 12:
            d = dilate(m) & ~m
            cand = [j for j, (p2, c2, m2) in enumerate(chunks) if j != k and (m2 & d).any()]
            if cand:
                j = max(cand, key=lambda j: (chunks[j][2] & d).sum())
                chunks[j] = (chunks[j][0], chunks[j][1], chunks[j][2] | m); del chunks[k]; changed = True; break
NEXT = max(defs) + 1
newid = []
for pid, ci, m in chunks:
    if pid is None: pid = NEXT; NEXT += 1
    newid.append(pid); new[m] = pid
lake_ids = set(newid)
# grobla do wysp: chronione prowincje odciete jeziorem dostaja przesmyk 5 px do ladu
def land_ok(q): return q not in lake_ids and typ(q) == 'land'
for p in sorted(prot):
    if p not in tot: continue
    m = new == p
    d = dilate(m) & ~m
    if any(land_ok(q) and defs[q][7] == '5' for q in np.unique(new[d])): continue
    # BFS przez jezioro
    prev = {}; q = deque(); 
    for y, x in np.argwhere(m): q.append((y, x)); prev[(y, x)] = None
    hit = None
    while q and hit is None:
        y, x = q.popleft()
        for ny, nx in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
            if 0 <= ny < h and 0 <= nx < w and (ny, nx) not in prev:
                v = new[ny, nx]
                if v in lake_ids: prev[(ny, nx)] = (y, x); q.append((ny, nx))
                elif land_ok(v) and v != p: hit = (y, x); break
    path = np.zeros((h, w), bool); c = hit
    while c is not None: path[c] = True; c = prev[c]
    for _ in range(2): path = dilate(path)
    path &= np.isin(new, list(lake_ids))
    new[path] = p
    print('grobla dla', p, int(path.sum()), 'px')
# spojnosc kawalkow jezior po groblach
for pid in sorted(lake_ids):
    cs = comps(new == pid)
    if len(cs) > 1:
        cs.sort(key=lambda c: -c.sum())
        for c in cs[1:]:
            d = dilate(c) & ~c
            nb = [q for q in new[d] if q in lake_ids and q != pid]
            if nb: new[c] = max(set(nb), key=nb.count); print('  kawalek jeziora', pid, int(c.sum()), '->', max(set(nb), key=nb.count))
            else: print('  UWAGA osobny kawalek jeziora', pid, int(c.sum()))
# resztki czesciowo zalanych: spojnosc
for p in sorted(partial):
    cs = comps(new == p)
    if not cs: raise SystemExit('prowincja %d zniknela' % p)
    if len(cs) > 1:
        cs.sort(key=lambda c: -c.sum())
        for c in cs[1:]:
            d = dilate(c) & ~c
            nb = [q for q in new[d] if q not in lake_ids and q != p and p2s.get(q) == p2s.get(p) and typ(q) == 'land']
            if nb: new[c] = max(set(nb), key=nb.count)
            else:
                nb = [q for q in new[d] if q in lake_ids]
                new[c] = max(set(nb), key=nb.count) if nb else p
for p in sorted(partial):
    if (new == p).sum() < 25: print('UWAGA mala resztka', p, (new == p).sum())
np.savez_compressed('plan.npz', new=new, I=I, off=np.array([X0, Y0]), lake_ids=np.array(sorted(lake_ids)),
                    drown=np.array(sorted(drown)), partial=np.array(sorted(partial)), comp=np.array([c[1] for c in chunks]), cids=np.array(newid))
print('zatopione prowincje:', len(drown), 'czesciowo:', len(partial), 'nowe id od', max(defs) + 1, 'do', NEXT - 1)
aff = sorted({p2s[p] for p in drown | partial if p in p2s})
print('stany dotkniete:', len(aff))
