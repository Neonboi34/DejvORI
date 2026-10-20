"""Mu -> archipelag: prowincje ladowe i morskie, stany, regiony, ciesniny, morskie unitstacks, woda na mapach.
Uzycie: mu12_build.py [apply]. Potem: mu9_terrain apply, mu8_rebuild, regfix, verify_all, crashcheck."""
import os, re, sys, json, heapq, random
import numpy as np
from collections import Counter, defaultdict
from common import *
from nd import flood, dilate, erode
from bmpraw import Bmp
APPLY = len(sys.argv) > 1 and sys.argv[1] == 'apply'
M = lambda *p: os.path.join(MOD, *p)
W, H = 5632, 2048
rng = np.random.default_rng(1212)
img, ids, defs = load_map(); st = load_states()
mu_states = sorted(s for s, d in st.items() if d['owner'] in MU_TAGS)
j1 = json.load(open('mu1.json'))
ABS = [s for s in j1['ABS'] if s in mu_states]
NEW_STATES = sorted(s for s in mu_states if s not in ABS)
muprov = {p for s in mu_states for p in st[s]['prov']}
full_sea = set(j1['full_sea'])
vst = {}                                              # stany wysp w wersji z gry
for s in ABS:
    f = [x for x in os.listdir(os.path.join(GAME, 'history', 'states')) if re.match(r'%d\s*-' % s, x)][0]
    t = nocom(open(os.path.join(GAME, 'history', 'states', f), encoding='utf-8-sig', errors='ignore').read())
    vst[s] = [int(x) for x in re.search(r'provinces\s*=\s*\{([^}]*)\}', t).group(1).split()]
abs_prov = {p for s in ABS for p in vst[s]}
FIRST_NEW = 13544
X0, Y0, w, h = 4900, 650, 2450, 1250
XS = (X0 + np.arange(w)) % W
win = ids[Y0:Y0 + h][:, XS].copy()
LANDc = np.isin(win, list(muprov))
ids0 = np.load('ids0.npy'); w0 = ids0[Y0:Y0 + h][:, XS]
zs = np.load('mu11_shape.npz'); NL = zs['NL']; main = zs['main']
WN = main & ~NL
seam = int(np.nonzero(XS == 0)[0][0])
def comps(mask):
    seen = np.zeros_like(mask); out = []
    for y, x in np.argwhere(mask):
        if not seen[y, x]:
            c = flood(mask, (y, x)); seen |= c; out.append(c)
    return out
C = sorted(full_sea & muprov)
c_land, c_sea = [], []
for p in C:
    V = w0 == p; lp, wp = int((V & NL).sum()), int((V & WN).sum())
    if wp >= lp and wp > 0: c_sea.append(p)
    elif lp > 0: c_land.append(p)
    else: raise SystemExit('morze %d bez miejsca' % p)
print('dawne morza: zostaja ladem', len(c_land), 'wracaja do morza', len(c_sea))
noise = rng.random((h, w))
for _ in range(3): noise = (noise + np.roll(noise, 1, 0) + np.roll(noise, -1, 0) + np.roll(noise, 1, 1) + np.roll(noise, -1, 1)) / 5
cost = 1.0 + 3.0 * (noise - noise.min()) / (noise.max() - noise.min())
def dijkstra(seeds, mask):
    lab = np.full((h, w), -1, np.int32); dist = np.full((h, w), np.inf); pq = []
    for k, px in enumerate(seeds):
        for y, x in px:
            if mask[y, x] and dist[y, x] > 0: dist[y, x] = 0; lab[y, x] = k; pq.append((0.0, y, x, k))
    heapq.heapify(pq)
    while pq:
        d, y, x, k = heapq.heappop(pq)
        if d > dist[y, x]: continue
        for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= ny < h and 0 <= nx < w and mask[ny, nx]:
                if {x, nx} == {seam - 1, seam}: continue
                nd_ = d + cost[ny, nx]
                if nd_ < dist[ny, nx]: dist[ny, nx] = nd_; lab[ny, nx] = k; heapq.heappush(pq, (nd_, ny, nx, k))
    return lab, dist
def disc(region):
    pts = np.argwhere(region); c = pts.mean(0); y, x = pts[np.argmin(((pts - c) ** 2).sum(1))]
    return [(int(a), int(b)) for a, b in pts if (a - y) ** 2 + (b - x) ** 2 <= 16]
def tess(mask, fixed, maxpx, name):
    seeds = [s for s, _ in fixed]; sid = [p for _, p in fixed]
    for it in range(8):
        lab, dist = dijkstra(seeds, mask)
        orph = mask & (lab < 0)
        if orph.any():
            for c in comps(orph): seeds.append(disc(c)); sid.append(None)
            continue
        sizes = np.bincount(lab[mask], minlength=len(seeds)); over = np.where(sizes > maxpx)[0]
        print(name, 'przebieg', it, 'prowincji', len(seeds), 'za duzych', len(over))
        if not len(over): break
        order = np.argsort(lab[mask]); labs = lab[mask][order]; pts = np.argwhere(mask)[order]; dd = dist[mask][order]
        for k, s0, e0 in zip(over, np.searchsorted(labs, over), np.searchsorted(labs, over, side='right')):
            j = s0 + int(np.argmax(dd[s0:e0])); y, x = pts[j]; seeds.append([(int(y), int(x))]); sid.append(None)
    lab, dist = dijkstra(seeds, mask)
    sizes = np.bincount(lab[mask], minlength=len(seeds))
    keep = [k for k in range(len(seeds)) if sid[k] is not None or sizes[k] >= 150]
    if len(keep) < len(seeds):
        seeds = [seeds[k] for k in keep]; sid = [sid[k] for k in keep]; lab, dist = dijkstra(seeds, mask)
        orph = mask & (lab < 0)
        if orph.any():
            for c in comps(orph): seeds.append(disc(c)); sid.append(None)
            lab, dist = dijkstra(seeds, mask)
    assert (lab[mask] >= 0).all(), name
    return lab, sid
fixed_land = []
for p in sorted(abs_prov):
    m = (w0 == p) & NL
    if m.any(): fixed_land.append(([tuple(map(int, v)) for v in np.argwhere(m)], p))
for p in c_land: fixed_land.append((disc((w0 == p) & NL), p))
labL, sidL = tess(NL, fixed_land, 2900, 'lad')
fixed_sea = [(disc((w0 == p) & WN), p) for p in c_sea]
labS, sidS = tess(WN, fixed_sea, 5200, 'morze')
nxt = FIRST_NEW
pidL = []
for s in sidL:
    if s is None: pidL.append(nxt); nxt += 1
    else: pidL.append(s)
pidS = []
for s in sidS:
    if s is None: pidS.append(nxt); nxt += 1
    else: pidS.append(s)
new = win.copy()
new[NL] = np.array(pidL)[labL[NL]]; new[WN] = np.array(pidS)[labS[WN]]
landset = set(pidL) | {p for p in muprov if ((win == p) & LANDc & ~main).any()}
seaset_new = set(pidS)
outer_far = LANDc & ~main
multi = {p for p in abs_prov if ((win == p) & outer_far).any()}
isl_land = NL | outer_far
def fix_frag(p):
    cs = comps(new == p)
    if len(cs) <= 1: return 0
    cs.sort(key=lambda c: -c.sum())
    for c in cs[1:]:
        lk = bool(isl_land[tuple(np.argwhere(c)[0])])
        d = dilate(c) & ~c & main
        nb = [int(q) for q, l in zip(new[d], isl_land[d]) if int(q) != p and l == lk]
        if nb: new[c] = max(set(nb), key=nb.count)
    return 1
for rnd in range(25):
    a, b, c, d = new[:-1, :-1], new[:-1, 1:], new[1:, :-1], new[1:, 1:]
    pts = np.argwhere((a != b) & (a != c) & (a != d) & (b != c) & (b != d) & (c != d)); touched = set()
    for y, x in pts:
        cell = [(y, x), (y, x + 1), (y + 1, x), (y + 1, x + 1)]
        orth = {(y, x): [(y, x + 1), (y + 1, x)], (y, x + 1): [(y, x), (y + 1, x + 1)], (y + 1, x): [(y, x), (y + 1, x + 1)], (y + 1, x + 1): [(y, x + 1), (y + 1, x)]}
        done = False
        for q in cell:
            if not main[q]: continue
            for r in orth[q]:
                if isl_land[r] == isl_land[q] and main[r] and not ({r[1], q[1]} == {seam - 1, seam}):
                    touched |= {int(new[c_]) for c_ in cell}; new[q] = new[r]; done = True; break
            if done: break
        if not done:
            for q in cell:
                if main[q] and not isl_land[q]:
                    r = next((r for r in orth[q] if isl_land[r] and main[r] and not ({r[1], q[1]} == {seam - 1, seam})), None)
                    if r is not None:
                        touched |= {int(new[c_]) for c_ in cell}; new[q] = new[r]; isl_land[q] = True; NL[q] = True; WN[q] = False; break
    nfr = sum(fix_frag(p) for p in touched - multi)
    print('runda', rnd, 'X', len(pts), 'kawalki', nfr)
    if not len(pts) and not nfr: break
allnew = sorted(p for p in set(int(v) for v in np.unique(new[main])) if p >= FIRST_NEW)
ren = {p: FIRST_NEW + i for i, p in enumerate(allnew)}
if any(a_ != b_ for a_, b_ in ren.items()):
    m_ = new >= FIRST_NEW; new[m_] = np.vectorize(ren.get)(new[m_]); print('przenumerowano nowe id')
allnew = sorted(ren.values())
missing = [p for p in C + sorted(abs_prov) if not (new == p).any() and (win == p).any()]
assert not missing, ('zniknely', missing[:10])
land_ids = sorted(p for p in set(int(v) for v in np.unique(new[isl_land])))
sea_ids = sorted(p for p in set(int(v) for v in np.unique(new[WN])))
assert not (set(land_ids) & set(sea_ids)), set(land_ids) & set(sea_ids)
print('Mu: prowincje ladowe', len(land_ids), 'morskie', len(sea_ids), 'nowe id', len(allnew))
# ---------- sasiedztwo, regiony
A = np.concatenate([new[:-1].ravel(), new[:, :-1].ravel()]); B = np.concatenate([new[1:].ravel(), new[:, 1:].ravel()])
k = A != B; pairs = Counter(zip(A[k].tolist(), B[k].tolist()))
adj = defaultdict(Counter)
for (a1, b1), n in pairs.items(): adj[a1][b1] += n; adj[b1][a1] += n
rdir = M('map', 'strategicregions'); reg = {}; greg = {}
for f in os.listdir(rdir):
    for q in re.search(r'provinces\s*=\s*\{([^}]*)\}', nocom(open(os.path.join(rdir, f), 'rb').read().decode('utf-8-sig'))).group(1).split(): reg[int(q)] = f
gdir = os.path.join(GAME, 'map', 'strategicregions')
for f in os.listdir(gdir):
    for q in re.search(r'provinces\s*=\s*\{([^}]*)\}', nocom(open(os.path.join(gdir, f), 'rb').read().decode('utf-8-sig', 'ignore'))).group(1).split(): greg[int(q)] = f
preg, cent, size, side = {}, {}, {}, {}
for p in land_ids + sea_ids:
    m = new == p; ys_, xs_ = np.nonzero(m); cent[p] = (ys_.mean(), xs_.mean()); size[p] = len(ys_); side[p] = xs_.mean() >= seam
for p in land_ids:
    under = Counter(int(v) for v in win[new == p])
    preg[p] = Counter({reg[q]: n for q, n in under.items() if q in reg}).most_common(1)[0][0]
oldsea = {p for p in defs if defs[p][4] == 'sea'} - set(C)
for p in sea_ids:
    if p in greg and os.path.exists(os.path.join(rdir, greg[p])): preg[p] = greg[p]; continue
    nb = Counter()
    for q, n in adj[p].items():
        if q in oldsea and q in reg: nb[reg[q]] += n
        elif q in greg and q in c_sea: nb[greg[q]] += n
    if not nb:
        under = Counter(int(v) for v in win[new == p]); nb = Counter({reg[q]: n for q, n in under.items() if q in reg})
    preg[p] = nb.most_common(1)[0][0]
# ---------- stany: rosna po ladzie (wyspy), w obrebie regionu i strony szwu
free = [p for p in land_ids if p not in abs_prov]
ladj = {p: {q for q in adj[p] if q in set(land_ids)} for p in land_ids}
TARGET = 14
groups = []; by = defaultdict(list)
for p in free: by[(preg[p], side[p])].append(p)
for key, ps in by.items():
    left = set(ps)
    while left:
        s = min(left, key=lambda p: (cent[p][1], cent[p][0])); grp = [s]; left.discard(s); fr = {q for q in ladj[s] if q in left}
        cy, cx = cent[s]
        while fr and len(grp) < TARGET:
            q = min(fr, key=lambda q: (cent[q][0] - cy) ** 2 + (cent[q][1] - cx) ** 2)
            fr.discard(q); left.discard(q); grp.append(q); fr |= {r for r in ladj[q] if r in left}
            cy = np.mean([cent[r][0] for r in grp]); cx = np.mean([cent[r][1] for r in grp])
        groups.append([key, grp])
def gc(g): return np.mean([cent[p][0] for p in g]), np.mean([cent[p][1] for p in g])
changed = True
while changed:
    changed = False
    for gi, (key, grp) in enumerate(groups):
        if len(grp) >= 5: continue
        cy, cx = gc(grp)
        cand = [(gj, (gc(g2)[0] - cy) ** 2 + (gc(g2)[1] - cx) ** 2) for gj, (k2, g2) in enumerate(groups) if gj != gi and k2 == key]
        if not cand: cand = [(gj, (gc(g2)[0] - cy) ** 2 + (gc(g2)[1] - cx) ** 2) for gj, (k2, g2) in enumerate(groups) if gj != gi and k2[1] == key[1]]
        gj = min(cand, key=lambda t: t[1])[0]
        for p in grp: preg[p] = groups[gj][0][0]
        groups[gj][1] += grp; del groups[gi]; changed = True; break
print('stanow:', len(groups), sorted(len(g) for _, g in groups))
# nazwy
old_names = []
for f in sorted(os.listdir(M('history', 'states'))):
    m = re.match(r'(\d+)-Mu (.+)\.txt$', f)
    if m and int(m.group(1)) in NEW_STATES and m.group(2) != 'Hiranyapura': old_names.append(m.group(2))
SYL = ['ra', 'mu', 'ka', 'na', 'ti', 'lo', 'ha', 'ma', 'ke', 'oa', 'ui', 'hi', 'ro', 'ta', 'nu', 'pa', 'ri', 'ko', 'la', 'mo', 'ku', 'te', 'po']
SUF = ['pura', 'nui', 'mar', 'tea', 'lan', 'ari', 'hana', 'uru', 'ka', 'mea', 'motu']
used = set(old_names) | {'Hiranyapura'}
def nm():
    while True:
        n = (''.join(rng.choice(SYL) for _ in range(int(rng.integers(1, 3)))) + rng.choice(SUF)).capitalize()
        if n not in used and len(n) < 16: used.add(n); return n
lyx = np.argwhere(NL).mean(0)
cap_g = max(range(len(groups)), key=lambda g: -min((cent[p][0] - lyx[0]) ** 2 + (cent[p][1] - lyx[1]) ** 2 for p in groups[g][1]) + 1e6 * (len(groups[g][1]) >= 8))
states = []
for gi, (key, grp) in enumerate(groups):
    cap = gi == cap_g; gy, gx = gc(grp)
    vp = min(grp, key=lambda p: (cent[p][0] - gy) ** 2 + (cent[p][1] - gx) ** 2)
    area = sum(size[p] for p in grp)
    states.append(dict(id=1152 + gi, name='Hiranyapura' if cap else (old_names.pop(0) if old_names else nm()), vp=vp,
                       vpname='Hiranyapura' if cap else nm(), vpval=25 if cap else int(rng.choice([1, 2, 3, 5])), prov=sorted(grp), capital=cap,
                       manpower=int(area * 450 * rng.uniform(0.7, 1.3)),
                       category='megalopolis' if cap else str(rng.choice(['rural', 'town', 'town', 'large_town', 'pastoral'])),
                       infra=4 if cap else int(rng.choice([2, 3]))))
# ---------- ciesniny miedzy wyspami (morze o szerokosci do ~14 px)
lab_isl = np.full((h, w), -1, int)
for i, c in enumerate(comps(isl_land & main)): lab_isl[c] = i
pisl = {p: Counter(lab_isl[new == p].tolist()).most_common(1)[0][0] for p in land_ids if (new == p).any() and (lab_isl[new == p] >= 0).any()}
straits = {}
for s in sea_ids:
    lnb = [q for q in adj[s] if q in pisl]
    for i in range(len(lnb)):
        for jx in range(i + 1, len(lnb)):
            a1, b1 = lnb[i], lnb[jx]
            if pisl[a1] == pisl[b1]: continue
            pa = np.argwhere(new == a1); pb = np.argwhere(new == b1)
            if np.hypot(*(np.array(cent[a1]) - cent[b1])) > 90: continue
            sa = pa[np.linspace(0, len(pa) - 1, min(len(pa), 300)).astype(int)]; sb = pb[np.linspace(0, len(pb) - 1, min(len(pb), 300)).astype(int)]
            dmin = np.sqrt(((sa[:, None] - sb[None]) ** 2).sum(-1)).min()
            key = tuple(sorted((pisl[a1], pisl[b1])))
            if dmin <= 14 and (key not in straits or dmin < straits[key][0]): straits[key] = (dmin, a1, b1, s)
print('ciesniny:', len(straits))
np.save('mu12_new.npy', new)
json.dump(dict(states=states, land=land_ids, sea=sea_ids, preg={str(k): v for k, v in preg.items()}, c_sea=c_sea, c_land=c_land,
               allnew=allnew, old_states=NEW_STATES, straits=[(int(a1), int(b1), int(s)) for _, a1, b1, s in straits.values()]), open('mu12.json', 'w'))
from PIL import Image
u, inv = np.unique(new, return_inverse=True); inv = inv.reshape(new.shape)
col = np.random.default_rng(3).integers(70, 220, (len(u), 3)).astype(np.uint8)
for i, p in enumerate(u):
    if p in set(sea_ids) or (p in defs and defs[p][4] == 'sea' and p not in muprov): col[i] = (30 + (p * 7) % 40, 50 + (p * 13) % 40, 120 + (p * 3) % 50)
v = col[inv]; e = np.zeros(new.shape, bool); e[:-1] |= new[:-1] != new[1:]; e[:, :-1] |= new[:, :-1] != new[:, 1:]; v[e] = (v[e] * 0.6).astype(np.uint8)
Image.fromarray(v[:, 50:2300]).resize((1500, 833), Image.LANCZOS).save('prev_prowincje_arch.png')
if not APPLY: raise SystemExit('na sucho')
# ================= ZAPIS
seas_now = set(sea_ids); lands_now = set(land_ids)
raw = open(M('map', 'definition.csv'), 'rb').read().decode('latin-1'); lines = raw.split('\n'); eol = '\r' if lines[0].endswith('\r') else ''
used_c = {tuple(defs[p][1:4]) for p in defs if p < FIRST_NEW}
random.seed(1212); col = {}
for p in allnew:
    while True:
        cc = (random.randint(8, 250), random.randint(8, 250), random.randint(8, 250))
        if tuple(map(str, cc)) not in used_c: used_c.add(tuple(map(str, cc))); break
    col[p] = cc
sea_all = (oldsea | seas_now)
def coastal(p):
    if p in lands_now: return any(q in sea_all for q in adj[p])
    return any(q in lands_now or (q in defs and defs[q][4] == 'land') for q in adj[p])
keep = []
for ln in lines:
    a = ln.rstrip('\r').split(';')
    if len(a) >= 8 and a[0].isdigit():
        p = int(a[0])
        if p >= FIRST_NEW: continue
        if p in seas_now: a[4:8] = ['sea', 'true' if coastal(p) else 'false', 'ocean', '0']; ln = ';'.join(a) + ('\r' if ln.endswith('\r') else '')
        elif p in lands_now: a[5] = 'true' if coastal(p) else 'false'; ln = ';'.join(a) + ('\r' if ln.endswith('\r') else '')
        elif p in oldsea and any(q in lands_now for q in adj[p]) and a[5] != 'true': a[5] = 'true'; ln = ';'.join(a) + ('\r' if ln.endswith('\r') else '')
    keep.append(ln)
txt = '\n'.join(keep).rstrip('\r\n') + eol + '\n'
for p in allnew:
    if p in seas_now: txt += '%d;%d;%d;%d;sea;%s;ocean;0%s\n' % ((p,) + col[p] + ('true' if coastal(p) else 'false', eol))
    else: txt += '%d;%d;%d;%d;land;%s;plains;6%s\n' % ((p,) + col[p] + ('true' if coastal(p) else 'false', eol))
open(M('map', 'definition.csv'), 'wb').write(txt.encode('latin-1'))
pb = Bmp(M('map', 'provinces.bmp')); pix = pb.pixels(); sub = pix[Y0:Y0 + h][:, XS].copy()
for p in set(int(v) for v in np.unique(new[main])):
    sub[(new == p) & main] = col.get(p) or tuple(int(v) for v in defs[p][1:4])
pix[Y0:Y0 + h, XS] = sub; pb.put(pix); pb.save()
# woda: wysokosc, teren, drzewa, rzeki
dw = np.zeros((h, w)); cur = WN.copy()
for i in range(25): dw[cur] += 1; cur = erode(cur)
hb = Bmp(M('map', 'heightmap.bmp')); hm = hb.pixels(); hw = hm[Y0:Y0 + h][:, XS].copy()
hw[WN] = np.clip(92 - dw[WN] * 0.5, 78, 92).astype(np.uint8); hm[Y0:Y0 + h, XS] = hw; hb.put(hm); hb.save()
tb = Bmp(M('map', 'terrain.bmp')); tp = tb.pixels(); tw = tp[Y0:Y0 + h][:, XS].copy(); tw[WN] = 15; tp[Y0:Y0 + h, XS] = tw; tb.put(tp); tb.save()
rb = Bmp(M('map', 'rivers.bmp')); r = rb.pixels(); rw = r[Y0:Y0 + h][:, XS].copy(); rw[WN] = 254; r[Y0:Y0 + h, XS] = rw; rb.put(r); rb.save()
trb = Bmp(M('map', 'trees.bmp')); tr = trb.pixels(); S_ = W / tr.shape[1]
ys_, xs_ = np.nonzero(WN); ty = ((Y0 + ys_) / S_).astype(int); tx = (XS[xs_] / S_).astype(int); tr[ty, tx] = 0; trb.put(tr); trb.save()
# regiony
want = {p: preg[p] for p in land_ids + sea_ids}
drop = {p for p in muprov if p >= FIRST_NEW} - set(want)
for f in os.listdir(rdir):
    rawf = open(os.path.join(rdir, f), 'rb').read(); t = rawf.decode('utf-8-sig'); m = re.search(r'provinces\s*=\s*\{([^}]*)\}', t)
    body = m.group(1); out = []; ch = False
    for l in body.split('\n'):
        code, sep, com = l.partition('#')
        if not sep:
            l2 = re.sub(r'(?<!\S)(\d+)(?!\S)\s?', lambda mm: '' if (int(mm.group(1)) in drop or (int(mm.group(1)) in want and want[int(mm.group(1))] != f)) else mm.group(0), l)
            ch |= l2 != l; l = l2
        out.append(l)
    have = {int(x) for l in out for x in l.partition('#')[0].split()}
    add = [p for p, rr in want.items() if rr == f and p not in have]
    if add or ch:
        nb = ('\n\t\t' + ' '.join(map(str, add)) + ' ' if add else '') + '\n'.join(out)
        t = t[:m.start(1)] + nb + t[m.end(1):]
        ps = [int(x) for x in re.search(r'provinces\s*=\s*\{([^}]*)\}', nocom(t)).group(1).split()]
        if not ps: raise SystemExit('pusty region ' + f)
        if any(q in seas_now or (q in defs and defs[q][4] == 'sea' and q not in lands_now) for q in ps):
            t = t.replace('# naval_terrain', 'naval_terrain').replace(' # Mu: region bez morza', '')
        open(os.path.join(rdir, f), 'wb').write((b'\xef\xbb\xbf' if rawf.startswith(b'\xef\xbb\xbf') else b'') + t.encode('utf-8'))
# stany
for f in os.listdir(M('history', 'states')):
    m = re.match(r'(\d+)-Mu ', f)
    if m and int(m.group(1)) in NEW_STATES: os.remove(M('history', 'states', f))
for s in states:
    txt = ('state={\n\tid=%d\n\tname="STATE_%d" # Mu: %s\n\tmanpower = %d\n\tstate_category = %s\n\n\thistory={\n'
           '\t\towner = MUU\n\t\tadd_core_of = MUU\n\t\tvictory_points = {\n\t\t\t%d %d\n\t\t}\n\t\tbuildings = {\n\t\t\tinfrastructure = %d\n%s\t\t}\n\t}\n\n'
           '\tprovinces={\n\t\t%s \n\t}\n\n\tlocal_supplies=0.0\n}\n') % (
        s['id'], s['id'], s['name'], s['manpower'], s['category'], s['vp'], s['vpval'], s['infra'],
        '\t\t\tindustrial_complex = 6\n\t\t\tarms_factory = 4\n\t\t\tair_base = 4\n' if s['capital'] else ('\t\t\tindustrial_complex = 1\n' if rng.random() < 0.5 else ''),
        ' '.join(map(str, s['prov'])))
    open(M('history', 'states', '%d-Mu %s.txt' % (s['id'], s['name'])), 'wb').write(txt.encode('utf-8'))
for s in ABS:                                          # wyspy: lista prowincji jak w grze
    d = st[s]; t = d['raw'].decode('utf-8-sig'); m = re.search(r'provinces\s*=\s*\{([^}]*)\}', t)
    t = t[:m.start(1)] + '\n\t\t' + ' '.join(map(str, vst[s])) + ' \n\t' + t[m.end(1):]
    for v in re.findall(r'victory_points\s*=\s*\{\s*(\d+)', nocom(t)):
        if int(v) not in vst[s]: t = re.sub(r'(victory_points\s*=\s*\{\s*)%s(?!\d)' % v, r'\g<1>%d' % vst[s][0], t)
    open(os.path.join(MOD, 'history', 'states', d['file']), 'wb').write((b'\xef\xbb\xbf' if d['raw'].startswith(b'\xef\xbb\xbf') else b'') + t.encode('utf-8'))
cap = next(s for s in states if s['capital'])
hp = M('history', 'countries', 'MUU - Mu.txt'); ht = open(hp, encoding='utf-8').read()
open(hp, 'w', encoding='utf-8', newline='\n').write(re.sub(r'capital\s*=\s*\d+', 'capital = %d' % cap['id'], ht))
up = M('history', 'units', 'MUU_2026.txt'); ut = open(up, encoding='utf-8').read()
locs = [cap['vp']] * 6 + [s['vp'] for s in sorted(states, key=lambda s: -s['manpower']) if not s['capital']][:6]
it_ = iter(locs); open(up, 'w', encoding='utf-8', newline='\n').write(re.sub(r'location = \d+', lambda m: 'location = %d' % next(it_), ut))
def setloc(fname, kv, drop_pref):
    p = M('localisation', 'english', fname); b = open(p, 'rb').read().decode('utf-8-sig'); e = '\r\n' if '\r\n' in b else '\n'
    out = [l for l in b.split(e) if l.split(':')[0].strip() not in kv and not drop_pref(l.split(':')[0].strip())]
    while out and out[-1] == '': out.pop()
    out += [' %s: "%s"' % kv_ for kv_ in kv.items()]
    open(p, 'wb').write(b'\xef\xbb\xbf' + (e.join(out) + e).encode('utf-8'))
def is_old_state(k_):
    m = re.match(r'STATE_(\d+)$', k_); return bool(m) and int(m.group(1)) in NEW_STATES
def is_old_vp(k_):
    m = re.match(r'VICTORY_POINTS_(\d+)$', k_); return bool(m) and int(m.group(1)) >= FIRST_NEW
setloc('state_names_l_english.yml', {'STATE_%d' % s['id']: s['name'] for s in states}, is_old_state)
vpk = {'VICTORY_POINTS_%d' % s['vp']: s['vpname'] for s in states}
setloc('victory_points_l_english.yml', vpk, is_old_vp)
# unitstacks: wszystkie linie prowincji Mu (stare, nowe, morza) usuwamy; morskie od nowa; ladowe zrobi mu8_rebuild
kill = set(muprov) | set(C) | set(allnew) | seas_now | lands_now | drop
us = open(M('map', 'unitstacks.txt'), 'rb').read().decode('latin-1').split('\r\n')
out = [l for l in us if not (l.split(';')[0].isdigit() and int(l.split(';')[0]) in kill)]
tail = out and out[-1] == ''
if tail: out.pop()
STYPES = [t for t in range(39) if t not in (19, 20)]
for p in sea_ids:
    pts = np.argwhere(new == p); c = pts.mean(0); pts = pts[np.argsort(((pts - c) ** 2).sum(1))]
    for i, t in enumerate(STYPES):
        y, x = pts[(i * 5) % len(pts)]
        out.append('%d;%d;%.2f;%.2f;%.2f;%.2f;0.30' % (p, t, XS[x], hm[Y0 + y, XS[x]] / 10.0, H - 1 - (Y0 + y), 0.0))
if tail: out.append('')
open(M('map', 'unitstacks.txt'), 'wb').write('\r\n'.join(out).encode('latin-1'))
# budynki starych stanow, zaopatrzenie i kolej z nieistniejacymi prowincjami Mu
gone = set(NEW_STATES) - {s['id'] for s in states}
def filt(fn, bad):
    rawf = open(M('map', fn), 'rb').read().decode('latin-1'); e = '\r\n' if '\r\n' in rawf else '\n'
    open(M('map', fn), 'wb').write(e.join(l for l in rawf.split(e) if not bad(l)).encode('latin-1'))
notland = drop | seas_now
filt('buildings.txt', lambda l: l.split(';')[0].isdigit() and int(l.split(';')[0]) in gone)
filt('supply_nodes.txt', lambda l: len(l.split()) == 2 and int(l.split()[1]) in notland)
filt('railways.txt', lambda l: len(l.split()) > 2 and any(int(x) in notland or int(x) in muprov for x in l.split()[2:]))
# ciesniny
ap = M('map', 'adjacencies.csv'); rawa = open(ap, 'rb').read().decode('latin-1'); e = '\r\n' if '\r\n' in rawa else '\n'
rows = [l for l in rawa.split(e) if not l.endswith(';Mu strait')]
endi = len(rows)
for i in range(len(rows) - 1, -1, -1):
    if rows[i].startswith('-1;'): endi = i; break
add = ['%d;%d;sea;%d;-1;-1;-1;-1;;Mu strait' % (a1, b1, s) for _, a1, b1, s in straits.values()]
rows = rows[:endi] + add + rows[endi:]
open(ap, 'wb').write(e.join(rows).encode('latin-1'))
print('zapisane. prowincje ladowe', len(land_ids), 'morskie', len(sea_ids), 'stany', len(states), 'ciesniny', len(add))
