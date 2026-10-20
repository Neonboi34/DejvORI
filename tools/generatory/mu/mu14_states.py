"""Mu: stany od nowa - spojne kawalki wysp w obrebie jednego regionu, wysepki do najblizszego stanu.
Liczba stanow i id bez zmian (1152-1192 + 21 wchlonietych). python mu14_states.py [apply]"""
import os, re, sys
import numpy as np
from collections import defaultdict, Counter
from common import *
from PIL import Image
M = lambda *p: os.path.join(MOD, *p)
APPLY = 'apply' in sys.argv
rng = np.random.default_rng(14)
img, ids, defs = load_map(); H, W = ids.shape
st = load_states()
mu_states = sorted(s for s, d in st.items() if d['owner'] in MU_TAGS)
ABS = [s for s in mu_states if s < 1152]; NEW = [s for s in mu_states if s >= 1152]
mu = sorted({p for s in mu_states for p in st[s]['prov']})
cap = int(re.search(r'capital\s*=\s*(\d+)', open(M('history', 'countries', 'MUU - Mu.txt'), encoding='utf-8').read()).group(1))
reg = {}
for f in os.listdir(M('map', 'strategicregions')):
    t = nocom(open(M('map', 'strategicregions', f), 'rb').read().decode('utf-8-sig'))
    for p in re.search(r'provinces\s*=\s*\{([^}]*)\}', t).group(1).split(): reg[int(p)] = f
# okno rolowane przez szew
X0, Y0, w, h = 4900, 650, 2450, 1250
XS = (X0 + np.arange(w)) % W; win = ids[Y0:Y0 + h][:, XS]
cent, size = {}, {}
for p in mu:
    yy, xx = np.nonzero(win == p); cent[p] = np.array([yy.mean(), xx.mean()]); size[p] = len(yy)
    assert size[p] == int((ids == p).sum()), ('poza oknem', p)
A = np.concatenate([ids[:-1].ravel(), ids[:, :-1].ravel(), ids[:, -1]]); B = np.concatenate([ids[1:].ravel(), ids[:, 1:].ravel(), ids[:, 0]])
k = A != B; nbr = defaultdict(set)
for a, b in set(zip(A[k].tolist(), B[k].tolist())): nbr[a].add(b); nbr[b].add(a)
MU = set(mu)
def comps(ps, same=lambda a, b: True):
    ps = set(ps); out = []
    while ps:
        s = ps.pop(); c = {s}; q = [s]
        while q:
            x = q.pop()
            for r in nbr[x]:
                if r in ps and same(x, r): ps.discard(r); c.add(r); q.append(r)
        out.append(c)
    return out
# wygladzenie regionow na ladzie: okruchy regionu (< SM prowincji) do sasiedniego kawalka tej samej wyspy
SM = int(os.environ.get('SM', 8)); reg0 = dict(reg)
for isl in comps(mu):
    while True:
        pcs = comps(isl, lambda a, b: reg[a] == reg[b])
        if len(pcs) == 1: break
        small = [c for c in pcs if len(c) < SM]
        if not small: break
        c = min(small, key=len); bord = Counter()
        for p in c:
            for q in nbr[p]:
                if q in isl and q not in c: bord[reg[q]] += 1
        r = bord.most_common(1)[0][0]
        for p in c: reg[p] = r
moved = {p: (reg0[p], reg[p]) for p in mu if reg0[p] != reg[p]}
print('prowincji przeniesionych miedzy regionami:', len(moved))
SEAM = W - X0
side = lambda p: bool(cent[p][1] >= SEAM)
pieces = comps(mu, lambda a, b: reg[a] == reg[b] and side(a) == side(b))
# kotwice: stolica i wchloniete stany (najwiekszy VP, inaczej najwieksza prowincja)
def vps(s): return [(int(a), int(b)) for a, b in re.findall(r'victory_points\s*=\s*\{\s*(\d+)\s+([\d.]+)', nocom(st[s]['raw'].decode('utf-8-sig', 'ignore')))]
anchor = {}
for s in ABS + [cap]:
    v = sorted(vps(s), key=lambda t: -t[1])
    anchor[s] = v[0][0] if v else max(st[s]['prov'], key=lambda p: size[p])
assert len(set(anchor.values())) == len(anchor)
a2s = {p: s for s, p in anchor.items()}
key = lambda c: (reg[next(iter(c))], side(next(iter(c))))
MINP = 4; TOTAL = len(mu_states)
pc = lambda c: sum(size[p] for p in c)
def plan(T):
    ks = []
    for c in pieces:
        nf = sum(p in a2s for p in c)
        ks.append(max(nf, int(round(len(c) / T)) if len(c) >= MINP else 0))
    return ks
lo, hi = 2.0, 40.0
for _ in range(60):
    T = (lo + hi) / 2; n = sum(plan(T))
    if n > TOTAL: lo = T
    else: hi = T
ks = plan(hi)
# regiony bez stanu: najwiekszy kawalek dostaje 1
rk = defaultdict(int)
for c, kk in zip(pieces, ks): rk[key(c)] += kk
for r in []:
    i = max((i for i, c in enumerate(pieces) if key(c) == r), key=lambda i: len(pieces[i])); ks[i] = 1
while sum(ks) != TOTAL:
    cand = [i for i, c in enumerate(pieces) if ks[i]]
    if sum(ks) < TOTAL: i = max(cand, key=lambda i: len(pieces[i]) / ks[i]); ks[i] += 1
    else:
        cand = [i for i in cand if ks[i] > max(1, sum(p in a2s for p in pieces[i]))]
        i = min(cand, key=lambda i: len(pieces[i]) / (ks[i] - 1)); ks[i] -= 1
print('T=%.2f, kawalkow %d, z wlasnymi stanami %d' % (hi, len(pieces), sum(1 for x in ks if x)))
import heapq
WATERW = np.isin(win, [p for p in defs if defs[p][4] in ('sea', 'lake')])
_ec = {}
def ecost(p, q):
    k_ = (min(p, q), max(p, q))
    if k_ not in _ec:
        d = float(np.hypot(*(cent[p] - cent[q]))); n = max(4, int(d))
        yy = np.round(np.linspace(cent[p][0], cent[q][0], n)).astype(int); xx = np.round(np.linspace(cent[p][1], cent[q][1], n)).astype(int)
        wet = WATERW[yy, xx].mean()
        _ec[k_] = d * (1 + 12 * wet)   # przez ciesnine drogo: stany nie przechodza przez wode
    return _ec[k_]
BAL = float(os.environ.get('BAL', 12))   # kara za rozmiar stanu (wyrownuje stany)
def grow(c, seeds):
    own = {}; cnt = [0] * len(seeds); pq = [(0.0, 0.0, s, i) for i, s in enumerate(seeds)]
    while pq:
        _, d, p, i = heapq.heappop(pq)
        if p in own: continue
        own[p] = i; cnt[i] += 1
        for q in nbr[p]:
            if q in c and q not in own:
                dq = d + ecost(p, q); heapq.heappush(pq, (dq + BAL * cnt[i], dq, q, i))
    return own
def split(c, kk):
    fixed = [p for p in c if p in a2s]
    seeds = list(fixed)
    pts = sorted(c)
    if not seeds: seeds = [max(pts, key=lambda p: np.hypot(*(cent[p] - np.mean([cent[q] for q in pts], 0))))]
    while len(seeds) < kk:
        seeds.append(max((p for p in pts if p not in seeds), key=lambda p: min(np.hypot(*(cent[p] - cent[s])) for s in seeds)))
    for it in range(25):
        own = grow(c, seeds); new = []
        for i, s in enumerate(seeds):
            mem = [p for p in pts if own[p] == i]
            if s in a2s: new.append(s); continue
            # wazony srodek, kara za rozmiar przesuwa ziarno od wiekszych sasiadow
            m = np.average([cent[p] for p in mem], 0, weights=[size[p] for p in mem])
            new.append(min(mem, key=lambda p: np.hypot(*(cent[p] - m))))
        if new == seeds: break
        seeds = new
    own = grow(c, seeds)
    return [[p for p in pts if own[p] == i] for i in range(len(seeds))]
parts = []
for c, kk in zip(pieces, ks):
    if kk: parts += [[set(g), key(c)] for g in split(c, kk)]
# za male stany (bez kotwicy, < 4 prowincji) wchlania sasiad, a najwiekszy stan dzieli sie na dwa
for _ in range(20):
    small = [i for i, (g, rr) in enumerate(parts) if len(g) < 4 and not any(p in a2s for p in g)
             and any(q in parts[j][0] for p in g for q in nbr[p] for j in range(len(parts)) if j != i and parts[j][1] == rr)]
    if not small: break
    i = small[0]; g, rr = parts[i]
    nb_ = [j for j in range(len(parts)) if j != i and parts[j][1] == rr and any(q in parts[j][0] for p in g for q in nbr[p])]
    j = min(nb_, key=lambda j: len(parts[j][0])); parts[j][0] |= g; del parts[i]
    for big in sorted((k_ for k_, (g2, _) in enumerate(parts) if len(comps(g2)) == 1 and not any(p in a2s for p in g2)), key=lambda k_: -len(parts[k_][0])):
        hv = split(parts[big][0], 2)
        if min(map(len, hv)) >= 4: break
    g2, r2 = parts[big]; del parts[big]
    parts += [[set(x), r2] for x in hv]
    print('poprawka: maly stan', len(g), '-> sasiad', len(parts[j - (j > i)][0]) if j < len(parts) else '', '; podzielony', len(g2))
# brzegi prowincji (probka pikseli) do odleglosci brzeg-brzeg
edge = {}
for p in mu:
    yy, xx = np.nonzero(win == p)
    m = np.zeros(win.shape, bool); m[yy, xx] = True
    b = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
    e = np.argwhere(b)
    edge[p] = e[np.linspace(0, len(e) - 1, min(len(e), 120)).astype(int)]
def pdist(c, g):
    a = np.concatenate([edge[p] for p in c]); b = np.concatenate([edge[q] for q in g])
    return float(np.sqrt(((a[:, None] - b[None]) ** 2).sum(-1)).min())
# wysepki: do najblizszego stanu (brzeg-brzeg) po tej samej stronie szwu; region wysepki idzie za stanem
for c, kk in sorted(zip(pieces, ks), key=lambda t: -len(t[0])):
    if kk: continue
    sd = key(c)[1]; cc = np.mean([cent[p] for p in c], 0)
    cand = [i for i, (g, rr) in enumerate(parts) if rr[1] == sd and min(np.hypot(*(cent[q] - cc)) for q in g) < 300]
    best = min(cand, key=lambda i: pdist(c, parts[i][0]))
    for p in c: reg[p] = parts[best][1][0]
    parts[best][0] |= c
moved = {p: (reg0[p], reg[p]) for p in mu if reg0[p] != reg[p]}
print('prowincji przeniesionych miedzy regionami (z wysepkami):', len(moved))
assert len(parts) == TOTAL and sum(len(g) for g, _ in parts) == len(mu)
# id: kotwice, potem najwieksza zgodnosc ze starymi stanami
sid = [None] * len(parts)
for i, (g, _) in enumerate(parts):
    fa = [a2s[p] for p in g if p in a2s]; assert len(fa) <= 1, fa
    if fa: sid[i] = fa[0]
free = [s for s in NEW if s != cap]
ov = sorted(((len(parts[i][0] & set(st[s]['prov'])), i, s) for i in range(len(parts)) if sid[i] is None for s in free), reverse=True)
used = set()
for n, i, s in ov:
    if sid[i] is None and s not in used: sid[i] = s; used.add(s)
assert sorted(sid) == mu_states
newst = {s: sorted(parts[i][0]) for i, s in enumerate(sid)}
pieces_n = {s: len(comps(ps)) for s, ps in newst.items()}
print('rozmiary:', sorted(len(v) for v in newst.values())); print('male:', sorted((len(v), s) for s, v in newst.items() if len(v) < 5))
print('stany z wieloma wyspami:', sum(1 for v in pieces_n.values() if v > 1), 'max kawalkow', max(pieces_n.values()))
# podglad
pal = rng.integers(60, 230, (TOTAL, 3)); col = np.zeros((h, w, 3), np.uint8); col[:] = (25, 40, 70)
p2i = {p: i for i, s in enumerate(sid) for p in newst[s]}
lut = np.zeros(int(ids.max()) + 1, np.int32) - 1
for p, i in p2i.items(): lut[p] = i
li = lut[win]; m = li >= 0; col[m] = pal[li[m]]
e = np.zeros_like(m); e[:-1] |= (li[:-1] != li[1:]); e[:, :-1] |= (li[:, :-1] != li[:, 1:]); col[e & m] = 0
pe = np.zeros_like(m); pe[:-1] |= (win[:-1] != win[1:]); pe[:, :-1] |= (win[:, :-1] != win[:, 1:]); col[pe & m & ~e] = (col[pe & m & ~e] * 0.75).astype(np.uint8)
ys, xs = np.nonzero(m); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
from PIL import ImageDraw
pim = Image.fromarray(col[y0:y1 + 1, x0:x1 + 1]); dr = ImageDraw.Draw(pim)
for s in sid:
    ps = newst[s]; big = max(comps(ps), key=lambda c: sum(size[p] for p in c))
    c = np.average([cent[p] for p in big], 0, weights=[size[p] for p in big])
    dr.text((c[1] - x0 - 10, c[0] - y0 - 5), str(s), fill=(0, 0, 0))
pim.save(os.environ.get('PREVIEW', 'mu14_podglad.png'))
if not APPLY: sys.exit()
# ---------- regiony: tylko podmiana tokenow w bloku provinces (bez ruszania formatowania)
rd = M('map', 'strategicregions'); byf = defaultdict(lambda: ([], []))
for p, (a, b) in moved.items(): byf[a][0].append(p); byf[b][1].append(p)
for f, (rem, add) in byf.items():
    raw = open(os.path.join(rd, f), 'rb').read(); t = raw.decode('utf-8-sig')
    m_ = re.search(r'(provinces\s*=\s*\{)([^}]*)(\})', t)
    body = m_.group(2)
    for p in rem: body = re.sub(r'(?<!\d)%d(?!\d)' % p, '', body, count=1)
    core = body.rstrip(); tail = body[len(core):] or ' '
    body = core + (' ' + ' '.join(map(str, add)) if add else '') + tail
    t = t[:m_.start(2)] + body + t[m_.end(2):]
    open(os.path.join(rd, f), 'wb').write((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'') + t.encode('utf-8'))
# ---------- zapis stanow
allvp = {}   # VP zostaja przy prowincjach
pbld = {}    # budynki prowincji z historii
for s in mu_states:
    t = st[s]['raw'].decode('utf-8-sig', 'ignore')
    for a, b in re.findall(r'victory_points\s*=\s*\{\s*(\d+)\s+([\d.]+)\s*\}', nocom(t)): allvp[int(a)] = b
    bm = re.search(r'buildings\s*=\s*\{', t)
    if bm:
        i = bm.end(); depth = 1
        while depth: depth += {'{': 1, '}': -1}.get(t[i], 0); i += 1
        for pm in re.finditer(r'(\d+)\s*=\s*\{([^}]*)\}', t[bm.end():i - 1]): pbld[int(pm.group(1))] = pm.group(2).strip()
tot_mp = sum(int(re.search(r'manpower\s*=\s*(\d+)', st[s]['raw'].decode('utf-8-sig', 'ignore')).group(1)) for s in mu_states if s != cap)
tot_px = sum(size[p] for s in mu_states if s != cap for p in newst[s])
vploc = open(M('localisation', 'english', 'victory_points_l_english.yml'), 'rb').read().decode('utf-8-sig')
SYL = ['ra', 'mu', 'ka', 'na', 'ti', 'lo', 'ha', 'ma', 'ke', 'oa', 'ui', 'hi', 'ro', 'ta', 'nu', 'pa', 'ri', 'ko', 'la', 'mo', 'ku', 'te', 'po']
SUF = ['pura', 'nui', 'mar', 'tea', 'lan', 'ari', 'hana', 'uru', 'ka', 'mea', 'motu']
usedn = set(re.findall(r'"([^"]+)"', vploc))
def nm():
    while True:
        n = (''.join(rng.choice(SYL) for _ in range(int(rng.integers(1, 3)))) + rng.choice(SUF)).capitalize()
        if n not in usedn and len(n) < 16: usedn.add(n); return n
addloc = []
for s in mu_states:
    d = st[s]; t = d['raw'].decode('utf-8-sig', 'ignore'); ps = newst[s]
    vv = [(p, allvp[p]) for p in ps if p in allvp]
    if not vv:
        c = np.average([cent[p] for p in ps], 0, weights=[size[p] for p in ps]); p = min(ps, key=lambda p: np.hypot(*(cent[p] - c)))
        vv = [(p, '1')]
        if 'VICTORY_POINTS_%d:' % p not in vploc: addloc.append(' VICTORY_POINTS_%d: "%s"' % (p, nm()))
    vv.sort(key=lambda t: -float(t[1]))
    # usun stare VP i budynki prowincji, wstaw nowe
    t = re.sub(r'\n[ \t]*victory_points\s*=\s*\{[^}]*\}[ \t]*', '', t)
    bm = re.search(r'buildings\s*=\s*\{', t)
    if bm:
        i = bm.end(); depth = 1
        while depth: depth += {'{': 1, '}': -1}.get(t[i], 0); i += 1
        inner = re.sub(r'\n[ \t]*\d+\s*=\s*\{[^}]*\}', '', t[bm.end():i - 1]).rstrip()
        inner += ''.join('\n\t\t\t%d = {\n\t\t\t\t%s\n\t\t\t}' % (p, pbld[p]) for p in ps if p in pbld)
        t = t[:bm.end()] + inner + '\n\t\t}' + t[i:]
    vptxt = ''.join('\n\t\tvictory_points = {\n\t\t\t%d %s \n\t\t}' % (p, v) for p, v in vv)
    t = re.sub(r'(history\s*=\s*\{)', lambda m_: m_.group(1) + vptxt, t, count=1)
    t = re.sub(r'provinces\s*=\s*\{[^}]*\}', 'provinces={\n\t\t%s \n\t}' % ' '.join(map(str, ps)), t, count=1)
    if s != cap:
        mp = int(tot_mp * sum(size[p] for p in ps) / tot_px * rng.uniform(0.8, 1.2))
        t = re.sub(r'manpower\s*=\s*\d+', 'manpower = %d' % max(mp, 5000), t, count=1)
    bom = b'\xef\xbb\xbf' if d['raw'].startswith(b'\xef\xbb\xbf') else b''
    eol = '\r\n' if b'\r\n' in d['raw'] else '\n'
    t = t.replace('\r\n', '\n').replace('\n', eol)
    open(os.path.join(MOD, 'history', 'states', d['file']), 'wb').write(bom + t.encode('utf-8'))
if addloc:
    eol = '\r\n' if '\r\n' in vploc else '\n'
    vploc = vploc.rstrip('\r\n') + eol + eol.join(addloc) + eol
    open(M('localisation', 'english', 'victory_points_l_english.yml'), 'wb').write(b'\xef\xbb\xbf' + vploc.encode('utf-8'))
print('zapisane, nowe nazwy VP:', len(addloc))
