"""Mu: odchudzenie do ~650 prowincji i ~40 stanow. Kotwice: wyspy (stare id) i dawne morza (stare id).
Nowe id od 13544 bez dziur, nowe stany od 1152 bez dziur. Uzycie: mu10_merge.py [apply]"""
import os, re, sys, json, heapq, random
import numpy as np
from collections import Counter, defaultdict, deque
from common import *
from nd import flood, dilate, erode
from bmpraw import Bmp
APPLY = len(sys.argv) > 1 and sys.argv[1] == 'apply'
M = lambda *p: os.path.join(MOD, *p)
W, H = 5632, 2048
rng = np.random.default_rng(650)
img, ids, defs = load_map()
st = load_states()
mu_states = sorted(s for s, d in st.items() if d['owner'] in MU_TAGS)
j1 = json.load(open('mu1.json'))
ABS = [s for s in j1['ABS'] if s in mu_states]
NEW_STATES = sorted(s for s in mu_states if s not in ABS)
muprov = {p for s in mu_states for p in st[s]['prov']}
abs_prov = {p for s in ABS for p in st[s]['prov']}
full_sea = set(j1['full_sea'])
FIRST_NEW = 13544
old_new = sorted(p for p in muprov if p >= FIRST_NEW)
X0, Y0, w, h = 4900, 650, 2450, 1250
XS = (X0 + np.arange(w)) % W
win = ids[Y0:Y0 + h][:, XS].copy()
LAND = np.isin(win, list(muprov))
ids0 = np.load('ids0.npy'); w0 = ids0[Y0:Y0 + h][:, XS]
seam = int(np.nonzero(XS == 0)[0][0])          # kolumna okna z x=0; miedzy seam-1 i seam nie wolno przechodzic
z9 = np.load('mu9.npz'); hgt = z9['hgt']; bio = z9['bio']
BIOMES = ['plains', 'forest', 'jungle', 'hills', 'mountain', 'desert', 'marsh']
def comps(mask):
    seen = np.zeros_like(mask); out = []
    for y, x in np.argwhere(mask):
        if not seen[y, x]:
            c = flood(mask, (y, x)); seen |= c; out.append(c)
    return out
# wyspy daleko od ladu Mu (piksele poza glowna skladowa) zostaja jak sa
main = max(comps(LAND), key=lambda c: c.sum())
fixed_out = LAND & ~main
TES = main
# ---------- ziarna
seeds, sid = [], []
for p in sorted(abs_prov):
    m = (w0 == p) & TES
    if m.any(): seeds.append([tuple(map(int, v)) for v in np.argwhere(m)]); sid.append(p)
for p in sorted(full_sea & muprov):
    m = (win == p) & TES
    if not m.any(): continue
    pts = np.argwhere(m); c = pts.mean(0); y, x = pts[np.argmin(((pts - c) ** 2).sum(1))]
    seeds.append([(int(a), int(b)) for a, b in pts if (a - y) ** 2 + (b - x) ** 2 <= 25]); sid.append(p)
nfix = len(seeds)
noise = rng.random((h, w))
for _ in range(3): noise = (noise + np.roll(noise, 1, 0) + np.roll(noise, -1, 0) + np.roll(noise, 1, 1) + np.roll(noise, -1, 1)) / 5
cost = 1.0 + 3.0 * (noise - noise.min()) / (noise.max() - noise.min())
cost += np.clip((hgt - 120) / 40, 0, 1.5)              # grzbiety jako naturalne granice
def dijkstra(seeds):
    lab = np.full((h, w), -1, np.int32); dist = np.full((h, w), np.inf); pq = []
    for k, px in enumerate(seeds):
        for y, x in px:
            if dist[y, x] > 0: dist[y, x] = 0; lab[y, x] = k; pq.append((0.0, y, x, k))
    heapq.heapify(pq)
    while pq:
        d, y, x, k = heapq.heappop(pq)
        if d > dist[y, x]: continue
        for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= ny < h and 0 <= nx < w and TES[ny, nx]:
                if (x == seam - 1 and nx == seam) or (x == seam and nx == seam - 1): continue
                nd_ = d + cost[ny, nx]
                if nd_ < dist[ny, nx]: dist[ny, nx] = nd_; lab[ny, nx] = k; heapq.heappush(pq, (nd_, ny, nx, k))
    return lab, dist
MAXL, MAXM = 2900, 3600
for it in range(6):
    lab, dist = dijkstra(seeds)
    orphan = TES & (lab < 0)
    for c in comps(orphan):
        y, x = np.argwhere(c)[0]; seeds.append([(int(y), int(x))]); sid.append(None)
    if orphan.any(): continue
    sizes = np.bincount(lab[TES], minlength=len(seeds))
    mtn = np.bincount(lab[TES & (hgt > 140)], minlength=len(seeds)) > 0.5 * np.maximum(sizes, 1)
    over = np.where(sizes > np.where(mtn, MAXM, MAXL))[0]
    print('przebieg', it, 'prowincji', len(seeds), 'za duzych', len(over), 'max', sizes.max())
    if not len(over): break
    order = np.argsort(lab[TES]); labs = lab[TES][order]; pts = np.argwhere(TES)[order]; dd = dist[TES][order]
    for k, s0, e0 in zip(over, np.searchsorted(labs, over), np.searchsorted(labs, over, side='right')):
        j = s0 + int(np.argmax(dd[s0:e0])); y, x = pts[j]; seeds.append([(int(y), int(x))]); sid.append(None)
lab, dist = dijkstra(seeds)
assert (lab[TES] >= 0).all()
pid = []; nxt = FIRST_NEW
for k, s in enumerate(sid):
    if s is None: pid.append(nxt); nxt += 1
    else: pid.append(s)
pid = np.array(pid)
new = win.copy(); new[TES] = pid[lab[TES]]
# spojnosc, X-crossing (tez przez szew), w petli
multi = {p for p in abs_prov if ((win == p) & fixed_out).any()}
def fix_frag(p):
    cs = comps(new == p)
    if len(cs) <= 1: return 0
    cs.sort(key=lambda c: -c.sum())
    for c in cs[1:]:
        d = dilate(c) & ~c & TES
        nb = [int(q) for q in new[d] if int(q) != p]
        if nb: new[c] = max(set(nb), key=nb.count)
    return 1
for rnd in range(20):
    a, b, c, d = new[:-1, :-1], new[:-1, 1:], new[1:, :-1], new[1:, 1:]
    pts = np.argwhere((a != b) & (a != c) & (a != d) & (b != c) & (b != d) & (c != d)); touched = set()
    for y, x in pts:
        cell = [(y, x), (y, x + 1), (y + 1, x), (y + 1, x + 1)]
        cand = [q for q in cell if TES[q]] or cell; q = cand[0]
        others = [new[r] for r in cell if r != q and TES[r] == TES[q] and (r[1] == q[1] or not ({r[1], q[1]} == {seam - 1, seam}))]
        if others: touched |= {int(new[r]) for r in cell}; new[q] = others[0]
    nfr = sum(fix_frag(p) for p in set(touched) - multi)
    print('runda', rnd, 'X', len(pts), 'kawalki', nfr)
    if not len(pts) and not nfr: break
land_ids = sorted(set(int(v) for v in np.unique(new[LAND])))
newids = sorted(p for p in land_ids if p >= FIRST_NEW)
assert newids == list(range(FIRST_NEW, FIRST_NEW + len(newids))), 'dziury w nowych id'
for p in land_ids:
    if p in multi: continue
    m = new == p; xs_ = np.nonzero(m)[1]
    assert not (xs_.min() < seam <= xs_.max()), ('przez szew', p)
lost = sorted(set(muprov) - set(land_ids))
print('prowincje Mu:', len(land_ids), 'nowe id', len(newids), 'usuniete id', len(lost), [p for p in lost if p < FIRST_NEW][:10])
assert all(p >= FIRST_NEW for p in lost), 'zniknelaby stara prowincja'
# ---------- sasiedztwo, regiony, strona szwu
A = np.concatenate([new[:-1].ravel(), new[:, :-1].ravel()]); B = np.concatenate([new[1:].ravel(), new[:, 1:].ravel()])
k = A != B; adj = defaultdict(set); lset = set(land_ids)
for a1, b1 in set(zip(A[k].tolist(), B[k].tolist())):
    if a1 in lset and b1 in lset: adj[a1].add(b1); adj[b1].add(a1)
rdir = M('map', 'strategicregions'); reg = {}
for f in os.listdir(rdir):
    for q in re.search(r'provinces\s*=\s*\{([^}]*)\}', nocom(open(os.path.join(rdir, f), 'rb').read().decode('utf-8-sig'))).group(1).split(): reg[int(q)] = f
preg, cent, size, side = {}, {}, {}, {}
for p in land_ids:
    m = new == p; under = Counter(int(v) for v in win[m])
    preg[p] = Counter({reg[q]: n for q, n in under.items() if q in reg}).most_common(1)[0][0]
    ys_, xs_ = np.nonzero(m); cent[p] = (ys_.mean(), xs_.mean()); size[p] = len(ys_); side[p] = xs_.mean() >= seam
# ---------- stany
free = [p for p in land_ids if p not in abs_prov]
TARGET = 15
groups = []; by = defaultdict(list)
for p in free: by[(preg[p], side[p])].append(p)
for key, ps in by.items():
    left = set(ps)
    while left:
        s = min(left, key=lambda p: (cent[p][1], cent[p][0])); grp = [s]; left.discard(s); fr = {q for q in adj[s] if q in left}
        cy, cx = cent[s]
        while fr and len(grp) < TARGET:
            q = min(fr, key=lambda q: (cent[q][0] - cy) ** 2 + (cent[q][1] - cx) ** 2)
            fr.discard(q); left.discard(q); grp.append(q); fr |= {r for r in adj[q] if r in left}
            cy = np.mean([cent[r][0] for r in grp]); cx = np.mean([cent[r][1] for r in grp])
        groups.append([key, grp])
changed = True
while changed:
    changed = False
    for gi, (key, grp) in enumerate(groups):
        if len(grp) >= 6: continue
        nb = Counter()
        for p in grp:
            for q in adj[p]:
                for gj, (k2, g2) in enumerate(groups):
                    if gj != gi and q in g2 and k2[1] == key[1]: nb[(gj, k2 == key)] += 1
        same = Counter({g: n for (g, s), n in nb.items() if s}) or Counter({g: n for (g, s), n in nb.items()})
        if same:
            gj = same.most_common(1)[0][0]
            for p in grp: preg[p] = groups[gj][0][0]
            groups[gj][1] += grp; del groups[gi]; changed = True; break
print('stanow:', len(groups), sorted(len(g) for _, g in groups))
# teren prowincji z pikseli (jak mu9)
terr = {}
for p in land_ids:
    m = new == p; mh = hgt[m].mean() if (m & TES).any() else 100; c = Counter(bio[m].tolist())
    if mh > 150 or c[4] > 0.45 * m.sum(): terr[p] = 'mountain'
    elif mh > 122 or (c[3] + c[4]) > 0.45 * m.sum(): terr[p] = 'hills'
    else:
        low = Counter({kk: v for kk, v in c.items() if kk not in (3, 4)}); terr[p] = BIOMES[low.most_common(1)[0][0]] if low else 'hills'
# nazwy (stare nazwy stanow uzyte ponownie, reszta nowa)
old_names = {}
for f in os.listdir(M('history', 'states')):
    m = re.match(r'(\d+)-Mu (.+)\.txt$', f)
    if m: old_names[int(m.group(1))] = m.group(2)
names = [old_names[s] for s in sorted(old_names) if s in NEW_STATES and not old_names[s].startswith('Far')]
ly, lx = np.argwhere(TES).mean(0)
cap_g = min(range(len(groups)), key=lambda g: min((cent[p][0] - ly) ** 2 + (cent[p][1] - lx) ** 2 for p in groups[g][1]))
SYL = ['ra', 'mu', 'ka', 'na', 'ti', 'lo', 'ha', 'ma', 'ke', 'oa', 'ui', 'hi', 'ro', 'ta', 'nu', 'pa', 'ri', 'ko', 'la', 'mo', 'ku', 'te', 'po']
SUF = ['pura', 'nui', 'mar', 'tea', 'lan', 'ari', 'hana', 'uru', 'ka', 'mea']
used = set(names)
def nm():
    while True:
        n = (''.join(rng.choice(SYL) for _ in range(int(rng.integers(1, 3)))) + rng.choice(SUF)).capitalize()
        if n not in used and len(n) < 16: used.add(n); return n
states = []
names = [n for n in names if n != 'Hiranyapura']
for gi, (key, grp) in enumerate(groups):
    sidn = 1152 + gi; cap = gi == cap_g
    gy = np.mean([cent[p][0] for p in grp]); gx = np.mean([cent[p][1] for p in grp])
    vp = min([p for p in grp if terr[p] != 'mountain'] or grp, key=lambda p: (cent[p][0] - gy) ** 2 + (cent[p][1] - gx) ** 2)
    if cap: terr[vp] = 'urban'
    area = sum(size[p] for p in grp); mshare = np.mean([terr[p] in ('mountain', 'hills') for p in grp])
    states.append(dict(id=sidn, name='Hiranyapura' if cap else (names.pop(0) if names else nm()), vp=vp, vpname='Hiranyapura' if cap else nm(),
                       vpval=25 if cap else int(rng.choice([1, 2, 3, 5])), prov=sorted(grp), capital=cap,
                       manpower=int(area * (180 if mshare > 0.5 else 520) * rng.uniform(0.7, 1.3)),
                       category='megalopolis' if cap else str(rng.choice(['rural', 'town', 'town', 'large_town', 'pastoral'] if mshare < 0.5 else ['wasteland', 'pastoral', 'rural'])),
                       infra=4 if cap else int(rng.choice([2, 3]))))
print('stolica', states[cap_g]['id'], states[cap_g]['vp'])
np.save('mu10_new.npy', new)
json.dump(dict(states=states, terr={str(k): v for k, v in terr.items()}, preg={str(k): v for k, v in preg.items()}, lost=lost, newids=newids,
               old_states=NEW_STATES), open('mu10.json', 'w'))
if not APPLY: raise SystemExit('na sucho')
# ---------- zapis: provinces.bmp, definition
raw = open(M('map', 'definition.csv'), 'rb').read().decode('latin-1'); lines = raw.split('\n'); eol = '\r' if lines[0].endswith('\r') else ''
dl = {}
keep_lines = []
for ln in lines:
    a = ln.rstrip('\r').split(';')
    if len(a) >= 8 and a[0].isdigit() and int(a[0]) >= FIRST_NEW: continue      # nowe id Mu piszemy od nowa
    keep_lines.append(ln)
used_c = {tuple(defs[p][1:4]) for p in defs if p < FIRST_NEW}
random.seed(6500); col = {}
for p in land_ids:
    if p < FIRST_NEW: col[p] = tuple(int(v) for v in defs[p][1:4]); continue
    while True:
        c = (random.randint(8, 250), random.randint(8, 250), random.randint(8, 250))
        if tuple(map(str, c)) not in used_c: used_c.add(tuple(map(str, c))); break
    col[p] = c
sea = {p for p in defs if defs[p][4] == 'sea'}
coast = set()
for a1, b1 in set(zip(A[k].tolist(), B[k].tolist())):
    if a1 in lset and b1 in sea: coast.add(a1)
    if b1 in lset and a1 in sea: coast.add(b1)
for i, ln in enumerate(keep_lines):
    a = ln.rstrip('\r').split(';')
    if len(a) >= 8 and a[0].isdigit() and int(a[0]) in lset:
        p = int(a[0]); a[5] = 'true' if p in coast else 'false'; a[6] = terr[p]; keep_lines[i] = ';'.join(a) + ('\r' if ln.endswith('\r') else '')
txt = '\n'.join(keep_lines).rstrip('\r\n') + eol + '\n' + ''.join('%d;%d;%d;%d;land;%s;%s;6%s\n' % ((p,) + col[p] + ('true' if p in coast else 'false', terr[p], eol)) for p in newids)
open(M('map', 'definition.csv'), 'wb').write(txt.encode('latin-1'))
pb = Bmp(M('map', 'provinces.bmp')); pix = pb.pixels(); sub = pix[Y0:Y0 + h][:, XS].copy()
for p in land_ids:
    m = (new == p) & TES
    sub[m] = col[p]
pix[Y0:Y0 + h, XS] = sub; pb.put(pix); pb.save()
# ---------- regiony
want = {p: preg[p] for p in land_ids}
drop = set(lost)
for f in os.listdir(rdir):
    raw = open(os.path.join(rdir, f), 'rb').read(); t = raw.decode('utf-8-sig'); m = re.search(r'provinces\s*=\s*\{([^}]*)\}', t)
    body = m.group(1); out = []; ch = False
    for l in body.split('\n'):
        code, sep, com = l.partition('#')
        if not sep:
            l2 = re.sub(r'(?<!\S)(\d+)(?!\S)\s?', lambda mm: '' if (int(mm.group(1)) in drop or (int(mm.group(1)) in want and want[int(mm.group(1))] != f)) else mm.group(0), l)
            ch |= l2 != l; l = l2
        out.append(l)
    have = {int(x) for l in out for x in l.partition('#')[0].split()}
    add = [p for p, r in want.items() if r == f and p not in have]
    if add or ch:
        nb = ('\n\t\t' + ' '.join(map(str, add)) + ' ' if add else '') + '\n'.join(out)
        t = t[:m.start(1)] + nb + t[m.end(1):]
        if not re.search(r'\d', re.search(r'provinces\s*=\s*\{([^}]*)\}', nocom(t)).group(1)): raise SystemExit('pusty region ' + f)
        open(os.path.join(rdir, f), 'wb').write((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'') + t.encode('utf-8'))
# ---------- stany: stare pliki nowych stanow usuwamy, piszemy od nowa; wyspy: lista prowincji bez zmian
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
cap = next(s for s in states if s['capital'])
hp = M('history', 'countries', 'MUU - Mu.txt'); ht = open(hp, encoding='utf-8').read()
open(hp, 'w', encoding='utf-8', newline='\n').write(re.sub(r'capital\s*=\s*\d+', 'capital = %d' % cap['id'], ht))
up = M('history', 'units', 'MUU_2026.txt'); ut = open(up, encoding='utf-8').read()
locs = [cap['vp']] + [s['vp'] for s in sorted(states, key=lambda s: -s['manpower']) if not s['capital']][:11]
it_ = iter(locs); ut = re.sub(r'location = \d+', lambda m: 'location = %d' % next(it_), ut)
open(up, 'w', encoding='utf-8', newline='\n').write(ut)
# ---------- lokalizacja: nazwy stanow i VP (zamiana albo dopisanie), usuniecie kluczy po znikajacych id
def setloc(fname, kv, drop_keys=()):
    p = M('localisation', 'english', fname); b = open(p, 'rb').read().decode('utf-8-sig'); e = '\r\n' if '\r\n' in b else '\n'
    out = []
    for l in b.split(e):
        key = l.split(':')[0].strip()
        if key in kv or key in drop_keys: continue
        out.append(l)
    while out and out[-1] == '': out.pop()
    out += [' %s: "%s"' % (k_, v_) for k_, v_ in kv.items()]
    open(p, 'wb').write(b'\xef\xbb\xbf' + (e.join(out) + e).encode('utf-8'))
old_ids = set(NEW_STATES)
setloc('state_names_l_english.yml', {'STATE_%d' % s['id']: s['name'] for s in states},
       {'STATE_%d' % s for s in old_ids if s >= 1152 + len(states)})
setloc('victory_points_l_english.yml', {'VICTORY_POINTS_%d' % s['vp']: s['vpname'] for s in states},
       {'VICTORY_POINTS_%d' % p for p in range(FIRST_NEW, 16000) if p not in lset or p not in {s['vp'] for s in states}} - {'VICTORY_POINTS_%d' % s['vp'] for s in states})
print('zapisane: prowincje', len(land_ids), 'stany', len(states))
