"""Mu, naprawa po crashu: ciecie prowincji na szwie mapy, stany po jednej stronie szwu,
coastal z mapy, unitstacks, budynki portowe dla kazdej przybrzeznej prowincji MUU, kolej od nowa."""
import os, re, json, random, heapq
import numpy as np
from collections import defaultdict, Counter, deque
from common import *
from nd import flood, dilate, erode
from bmpraw import Bmp
M = lambda *p: os.path.join(MOD, *p)
W, H = 5632, 2048
rng = np.random.default_rng(77)
pb = Bmp(M('map', 'provinces.bmp')); pix = pb.pixels()
packed = (pix[..., 0].astype(np.int64) << 16) | (pix[..., 1].astype(np.int64) << 8) | pix[..., 2]
raw = open(M('map', 'definition.csv'), 'rb').read().decode('latin-1')
lines = raw.split('\n'); eol = '\r' if lines[0].endswith('\r') else ''
defs, idx, c2id = {}, {}, {}
for i, ln in enumerate(lines):
    a = ln.rstrip('\r').split(';')
    if len(a) >= 8 and a[0].isdigit():
        defs[int(a[0])] = a; idx[int(a[0])] = i; c2id[(int(a[1]) << 16) | (int(a[2]) << 8) | int(a[3])] = int(a[0])
u, inv = np.unique(packed, return_inverse=True)
ids = np.array([c2id[int(v)] for v in u])[inv].reshape(packed.shape)
st = load_states()
mu_states = [s for s, d in st.items() if d['owner'] in MU_TAGS]
p2s = {p: s for s in mu_states for p in st[s]['prov']}
muprov = set(p2s)
# okno rolowane
X0, Y0, w, h = 4900, 650, 2450, 1250
XS = (X0 + np.arange(w)) % W
win = ids[Y0:Y0 + h][:, XS].copy()
side = (XS < 2816)[None, :].repeat(h, 0)          # True = lewa strona mapy (Ameryka), False = prawa (Azja)
assert not np.isin(ids[:Y0], list(muprov)).any() and not np.isin(ids[Y0 + h:], list(muprov)).any()
outside = np.ones(W, bool); outside[XS] = False
assert not np.isin(ids[:, outside], list(muprov)).any(), 'prowincje MUU poza oknem'
def comps(mask):
    seen = np.zeros_like(mask); out = []
    for y, x in np.argwhere(mask):
        if not seen[y, x]:
            c = flood(mask, (y, x)); seen |= c; out.append(c)
    return out
# ---------- 1. ciecie na szwie
NEXT = max(defs) + 1; newp = []; split_of = {}
cross = [p for p in muprov if (win == p)[side].any() and (win == p)[~side].any()]
print('przez szew:', len(cross))
for p in cross:
    m = win == p
    a_, b_ = m & side, m & ~side
    small = a_ if a_.sum() < b_.sum() else b_
    for c in comps(small):
        d = dilate(c) & ~c & (side == side[tuple(np.argwhere(c)[0])])
        nb = [int(q) for q in win[d] if int(q) in muprov and int(q) != p and int(q) not in cross]
        if c.sum() < 80 and nb:
            win[c] = max(set(nb), key=nb.count)
        else:
            win[c] = NEXT; split_of[NEXT] = p; newp.append(NEXT); NEXT += 1
print('nowe prowincje z ciecia:', newp)
ids[Y0:Y0 + h, XS] = win
# ---------- 2. stany po jednej stronie szwu
pside = {}
for p in muprov | set(newp):
    m = win == p
    if m.any(): pside[p] = bool(side[m].mean() > 0.5)
for p in newp: p2s[p] = p2s[split_of[p]]
A = np.concatenate([win[:-1].ravel(), win[:, :-1].ravel()]); B = np.concatenate([win[1:].ravel(), win[:, 1:].ravel()])
k = A != B; cnt_pairs = Counter(zip(A[k].tolist(), B[k].tolist()))
adj = defaultdict(Counter)
for (a1, b1), n in cnt_pairs.items(): adj[a1][b1] += n; adj[b1][a1] += n
def state_side(s):
    ps = [p for p, ss in p2s.items() if ss == s and p in pside]
    return Counter(pside[p] for p in ps).most_common(1)[0][0] if ps else None
moved = 0
for it in range(20):
    ch = False
    sside = {s: state_side(s) for s in set(p2s.values())}
    for p, s in list(p2s.items()):
        if p not in pside or pside[p] == sside[s]: continue
        cand = Counter()
        for q, n in adj[p].items():
            if q in p2s and pside.get(q) == pside[p] and sside[p2s[q]] == pside[p]: cand[p2s[q]] += n
        if cand: p2s[p] = cand.most_common(1)[0][0]; moved += 1; ch = True
    if not ch: break
sside = {s: state_side(s) for s in set(p2s.values())}
left = [p for p, s in p2s.items() if p in pside and pside[p] != sside[s]]
NEW_STATE = max(int(re.match(r'\s*(\d+)', f).group(1)) for f in os.listdir(M('history', 'states')) if re.match(r'\s*\d+', f)) + 1
extra_states = []
if left:
    grp = defaultdict(list)
    for p in left: grp[p2s[p]].append(p)
    for s, ps in grp.items():
        ns = NEW_STATE; NEW_STATE += 1; extra_states.append((ns, s, ps))
        for p in ps: p2s[p] = ns
print('przeniesione do sasiednich stanow:', moved, 'nowe stany:', [(a, b, len(c)) for a, b, c in extra_states])
# ---------- 3. definition: coastal z mapy + nowe linie
sea = {p for p in defs if defs[p][4] == 'sea'}
coast = set()
for (a1, b1) in cnt_pairs:
    if a1 in p2s and b1 in sea: coast.add(a1)
    if b1 in p2s and a1 in sea: coast.add(b1)
used = {tuple(a[1:4]) for a in defs.values()}
random.seed(4321); color = {}
for p in newp:
    while True:
        c = (random.randint(8, 250), random.randint(8, 250), random.randint(8, 250))
        if tuple(map(str, c)) not in used: used.add(tuple(map(str, c))); break
    color[p] = c
for p in p2s:
    if p in idx:
        a = defs[p][:]; a[5] = 'true' if p in coast else 'false'; lines[idx[p]] = ';'.join(a) + eol; defs[p] = a
for (a1, b1) in cnt_pairs:
    for s_, l_ in ((a1, b1), (b1, a1)):
        if s_ in sea and l_ in p2s and defs[s_][5] != 'true':
            a = defs[s_][:]; a[5] = 'true'; lines[idx[s_]] = ';'.join(a) + eol; defs[s_] = a
txt = '\n'.join(lines).rstrip('\r\n') + eol + '\n'
for p in newp:
    o = defs[split_of[p]]
    row = [str(p)] + list(map(str, color[p])) + ['land', 'true' if p in coast else 'false', o[6], o[7]]
    defs[p] = row; txt += ';'.join(row) + eol + '\n'
open(M('map', 'definition.csv'), 'wb').write(txt.encode('latin-1'))
sub = pix[Y0:Y0 + h][:, XS]
for p in newp: sub[win == p] = color[p]
pix[Y0:Y0 + h, XS] = sub
pb.put(pix); pb.save()
# ---------- 4. stany: listy prowincji, nowe pliki
names_new = []
by_state = defaultdict(list)
for p, s in p2s.items(): by_state[s].append(p)
for s in mu_states:
    d = st[s]; t = d['raw'].decode('utf-8-sig')
    m = re.search(r'provinces\s*=\s*\{([^}]*)\}', t)
    ps = sorted(by_state.get(s, []))
    if not ps: raise SystemExit('stan %d bez prowincji' % s)
    t = t[:m.start(1)] + '\n\t\t' + ' '.join(map(str, ps)) + ' \n\t' + t[m.end(1):]
    # VP poza stanem -> na najwieksza prowincje stanu
    for v in re.findall(r'victory_points\s*=\s*\{\s*(\d+)', nocom(t)):
        if int(v) not in ps:
            t = re.sub(r'(victory_points\s*=\s*\{\s*)%s(?!\d)' % v, r'\g<1>%d' % ps[0], t); print('VP przeniesiony', s, v)
    data = t.encode('utf-8')
    if d['raw'].startswith(b'\xef\xbb\xbf'): data = b'\xef\xbb\xbf' + data
    open(os.path.join(MOD, 'history', 'states', d['file']), 'wb').write(data)
for ns, s, ps in extra_states:
    nm = 'Seam ' + str(ns)
    txt = ('state={\n\tid=%d\n\tname="STATE_%d" # Mu: kawalek za szwem mapy\n\tmanpower = 20000\n\tstate_category = rural\n\n\thistory={\n'
           '\t\towner = MUU\n\t\tadd_core_of = MUU\n\t\tvictory_points = {\n\t\t\t%d 1\n\t\t}\n\t\tbuildings = {\n\t\t\tinfrastructure = 2\n\t\t}\n\t}\n\n'
           '\tprovinces={\n\t\t%s \n\t}\n\n\tlocal_supplies=0.0\n}\n') % (ns, ns, ps[0], ' '.join(map(str, sorted(ps))))
    open(M('history', 'states', '%d-Mu Far %d.txt' % (ns, ns)), 'wb').write(txt.encode('utf-8'))
    names_new.append((ns, ps[0]))
    mu_states.append(ns)
st = load_states()
# ---------- 5. regiony: kazdy stan w jednym regionie (wg wiekszosci), nowe id dopisane
rdir = M('map', 'strategicregions'); reg = {}; rraw = {}
for f in os.listdir(rdir):
    rraw[f] = open(os.path.join(rdir, f), 'rb').read()
    for q in re.search(r'provinces\s*=\s*\{([^}]*)\}', nocom(rraw[f].decode('utf-8-sig'))).group(1).split(): reg[int(q)] = f
want = {}
for s in mu_states:
    ps = st[s]['prov']
    r = Counter(reg[q] for q in ps if q in reg).most_common(1)[0][0]
    for q in ps: want[q] = r
for f in rraw:
    t = rraw[f].decode('utf-8-sig'); m = re.search(r'provinces\s*=\s*\{([^}]*)\}', t)
    body = m.group(1); out_lines = []
    for l in body.split('\n'):
        code, sep, com = l.partition('#')
        toks = [x for x in code.split() if not (int(x) in want and want[int(x)] != f)]
        out_lines.append(' '.join(toks) + (' ' if toks else '') + (sep + com if sep else ''))
    have = {int(x) for l in out_lines for x in l.partition('#')[0].split()}
    add = [q for q, r in want.items() if r == f and q not in have]
    nb = ('\n\t\t' + ' '.join(map(str, add)) + ' ' if add else '') + '\n'.join(out_lines)
    if nb != body:
        t = t[:m.start(1)] + nb + t[m.end(1):]
        open(os.path.join(rdir, f), 'wb').write((b'\xef\xbb\xbf' if rraw[f].startswith(b'\xef\xbb\xbf') else b'') + t.encode('utf-8'))
json.dump({'newp': newp, 'split_of': {str(k): v for k, v in split_of.items()}, 'extra_states': extra_states, 'names_new': names_new}, open('mu7.json', 'w'))
print('mapa, definition, stany i regiony zapisane')
