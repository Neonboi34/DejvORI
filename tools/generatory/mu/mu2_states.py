"""Mu, krok 2: regiony, stany, teren, nazwy. Wynik: mu2.json"""
import os, re, json
import numpy as np
from collections import Counter, defaultdict, deque
from common import *
from nd import dilate, erode

z = np.load('mu1.npz'); new = z['new']; R = z['R']; LAND = z['LAND']; BAND = z['BAND']
j = json.load(open('mu1.json'))
ABS = j['ABS']; abs_prov = set(j['abs_prov']); full_sea = set(j['full_sea'])
mu_ids = j['mu_ids']; newids = set(j['newids'])
st = load_states(); p2s = {p: s for s, d in st.items() for p in d['prov']}
h, w = new.shape
rng = np.random.default_rng(1932)

# regiony
rdir = os.path.join(MOD, 'map', 'strategicregions'); reg = {}
for f in os.listdir(rdir):
    t = nocom(open(os.path.join(rdir, f), 'rb').read().decode('utf-8-sig'))
    for p in re.search(r'provinces\s*=\s*\{([^}]*)\}', t).group(1).split(): reg[int(p)] = f
preg = {}
for p in mu_ids:
    if p in reg: preg[p] = reg[p]
    else:
        under = Counter(int(v) for v in R[new == p])
        preg[p] = Counter({reg[q]: n for q, n in under.items() if q in reg}).most_common(1)[0][0]

# geometria prowincji
cent, size, mnt = {}, {}, {}
order = np.argsort(new.ravel()); vals = new.ravel()[order]
uv, starts = np.unique(vals, return_index=True)
ends = np.r_[starts[1:], len(vals)]
yy, xx = np.divmod(order, w)
bandf = BAND.ravel()[order]
for p, s0, e0 in zip(uv, starts, ends):
    p = int(p)
    if p in set(mu_ids):
        cent[p] = (float(yy[s0:e0].mean()), float(xx[s0:e0].mean())); size[p] = int(e0 - s0)
        mnt[p] = float(bandf[s0:e0].mean())
# sasiedztwo
A = np.concatenate([new[:-1].ravel(), new[:, :-1].ravel()]); B = np.concatenate([new[1:].ravel(), new[:, 1:].ravel()])
k = A != B; adj = defaultdict(set)
mus = set(mu_ids)
for a, b in set(zip(A[k].tolist(), B[k].tolist())):
    if a in mus and b in mus: adj[a].add(b); adj[b].add(a)
sea_ids = set(int(v) for v in np.unique(new[~LAND]))
coastal = set()
for a, b in set(zip(A[k].tolist(), B[k].tolist())):
    if a in mus and b in sea_ids and b not in mus: coastal.add(a)
    if b in mus and a in sea_ids and a not in mus: coastal.add(b)

# stany: wzrost BFS w obrebie regionu, ~24 prowincje
free = [p for p in mu_ids if p not in abs_prov]
TARGET = 24
state_of = {}
groups = []
by_reg = defaultdict(list)
for p in free: by_reg[preg[p]].append(p)
for rg, ps in by_reg.items():
    left = set(ps)
    while left:
        s = min(left, key=lambda p: (cent[p][1], cent[p][0]))
        grp = [s]; left.discard(s); fr = set(q for q in adj[s] if q in left)
        cy, cx = cent[s]
        while fr and len(grp) < TARGET:
            q = min(fr, key=lambda q: (cent[q][0] - cy) ** 2 + (cent[q][1] - cx) ** 2)
            fr.discard(q); left.discard(q); grp.append(q)
            fr |= {r for r in adj[q] if r in left}
            cy = np.mean([cent[r][0] for r in grp]); cx = np.mean([cent[r][1] for r in grp])
        groups.append([rg, grp])
# male grupy (<8) doklejane do sasiada w tym samym regionie
changed = True
while changed:
    changed = False
    for gi, (rg, grp) in enumerate(groups):
        if len(grp) >= 8: continue
        nb = Counter()
        for p in grp:
            for q in adj[p]:
                for gj, (rg2, g2) in enumerate(groups):
                    if gj != gi and rg2 == rg and q in g2: nb[gj] += 1
        if not nb:
            for p in grp:
                for q in adj[p]:
                    for gj, (rg2, g2) in enumerate(groups):
                        if gj != gi and q in g2: nb[gj] += 1
        if nb:
            gj = nb.most_common(1)[0][0]
            for p in grp: preg[p] = groups[gj][0]
            groups[gj][1] += grp; del groups[gi]; changed = True; break
print('stanow Mu:', len(groups), 'rozmiary', sorted(len(g) for _, g in groups))

# teren: gory z pasma, nizina z szumu
noise = rng.random((h // 8 + 2, w // 8 + 2))
for _ in range(4):
    noise = (noise + np.roll(noise, 1, 0) + np.roll(noise, -1, 0) + np.roll(noise, 1, 1) + np.roll(noise, -1, 1)) / 5
noise = (noise - noise.min()) / (noise.max() - noise.min())
terr = {}
nvs = {p: noise[int(cent[p][0]) // 8, int(cent[p][1]) // 8] for p in mu_ids}
q1, q2 = np.quantile(list(nvs.values()), [0.3, 0.65])
for p in mu_ids:
    nv = nvs[p]
    if mnt[p] > 0.55: terr[p] = 'mountain' if rng.random() < 0.7 else 'hills'
    elif mnt[p] > 0.2: terr[p] = 'hills'
    elif nv < q1: terr[p] = 'plains'
    elif nv < q2: terr[p] = 'forest'
    else: terr[p] = 'jungle'
    if p in abs_prov and terr[p] == 'mountain': terr[p] = 'hills'

# nazwy
SYL = ['ra', 'mu', 'ka', 'na', 'ti', 'lo', 'ha', 'ma', 'ke', 'oa', 'ui', 'ze', 'hi', 'ro', 'ta', 'nu', 'pa', 'ri', 'ko', 'la',
       'ae', 'mo', 'ku', 'ne', 'sa', 'vo', 'ia', 'te', 'po', 'lu']
SUF = ['pura', 'nui', 'mar', 'tea', 'lan', 'ari', 'hana', 'uru', 'ka', 'mea']
used = set()
def name(kind='state'):
    while True:
        n = ''.join(rng.choice(SYL) for _ in range(int(rng.integers(1, 3)))) + rng.choice(SUF)
        n = n.capitalize()
        if kind == 'state' and rng.random() < 0.25: n = rng.choice(['Upper ', 'Lower ', 'Greater ', 'Old ', 'Sunward ']) + n
        if n not in used and len(n) <= 18: used.add(n); return n
# stolica: stan najblizej srodka ciezkosci ladu
ly, lx = np.argwhere(LAND).mean(0)
cap_g = min(range(len(groups)), key=lambda g: min((cent[p][0] - ly) ** 2 + (cent[p][1] - lx) ** 2 for p in groups[g][1]))
states = []
SID = 1152
for gi, (rg, grp) in enumerate(groups):
    gy = np.mean([cent[p][0] for p in grp]); gx = np.mean([cent[p][1] for p in grp])
    vp = min([p for p in grp if terr[p] != 'mountain'] or grp, key=lambda p: (cent[p][0] - gy) ** 2 + (cent[p][1] - gx) ** 2)
    is_cap = gi == cap_g
    nm = 'Hiranyapura' if is_cap else name()
    vpn = 'Hiranyapura' if is_cap else name('city')
    if is_cap: terr[vp] = 'urban'
    area = sum(size[p] for p in grp)
    mnt_share = np.mean([terr[p] in ('mountain', 'hills') for p in grp])
    states.append(dict(id=SID + gi, name=nm, vp=vp, vpname=vpn, vpval=25 if is_cap else int(rng.choice([1, 2, 3, 5])),
                       prov=sorted(grp), region=rg, capital=is_cap,
                       manpower=int(area * (180 if mnt_share > 0.5 else 520) * rng.uniform(0.7, 1.3)),
                       category='megalopolis' if is_cap else str(rng.choice(['rural', 'town', 'town', 'large_town', 'pastoral'] if mnt_share < 0.5 else ['wasteland', 'pastoral', 'rural'])),
                       infra=4 if is_cap else int(rng.choice([2, 3])),
                       coastal=any(p in coastal for p in grp)))
for s in ABS:
    assert all(preg.get(p, reg.get(p)) == reg.get(st[s]['prov'][0]) for p in st[s]['prov'] if p in mus), ('stan wyspy w wielu regionach', s)
json.dump(dict(states=states, terr=terr, coastal=sorted(coastal), preg=preg, cent={str(k): v for k, v in cent.items()},
               size={str(k): v for k, v in size.items()}, adj={str(k): sorted(v) for k, v in adj.items()}),
          open('mu2.json', 'w'))
print('stolica', states[cap_g]['id'], 'prowincja', states[cap_g]['vp'], 'przybrzeznych', len(coastal), Counter(terr.values()))
