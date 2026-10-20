"""Po mu14: rozbite regiony morskie -> (A) most z prowincji morskiej sasiada, (B) kawalek do sasiada. Stany zostaja w jednym regionie."""
import os, re
import numpy as np
from collections import defaultdict, Counter
from common import *
M = lambda *p: os.path.join(MOD, *p)
img, ids, defs = load_map(); H, W = ids.shape
st = load_states()
mu_states = sorted(s for s, d in st.items() if d['owner'] in MU_TAGS)
p2s = {p: s for s in mu_states for p in st[s]['prov']}
A = np.concatenate([ids[:-1].ravel(), ids[:, :-1].ravel(), ids[:, -1]]); B = np.concatenate([ids[1:].ravel(), ids[:, 1:].ravel(), ids[:, 0]])
k = A != B; bl = Counter(zip(A[k].tolist(), B[k].tolist())); nbr = defaultdict(Counter)
for (a, b), n in bl.items(): nbr[a][b] += n; nbr[b][a] += n
for row in open(M('map', 'adjacencies.csv'), encoding='latin-1'):
    a_ = row.split(';')
    if len(a_) > 3 and a_[0].isdigit() and a_[1].isdigit(): nbr[int(a_[0])][int(a_[1])] += 1; nbr[int(a_[1])][int(a_[0])] += 1
rd = M('map', 'strategicregions'); reg = {}; naval = {}; reg0 = {}
for f in os.listdir(rd):
    t = nocom(open(os.path.join(rd, f), 'rb').read().decode('utf-8-sig'))
    for p in re.search(r'provinces\s*=\s*\{([^}]*)\}', t).group(1).split(): reg[int(p)] = f
    naval[f] = 'naval_terrain' in t
reg0 = dict(reg); sea = {p for p in defs if defs[p][4] == 'sea'}
def members(f): return {p for p, r in reg.items() if r == f}
def comps(ps):
    ps = set(ps); out = []
    while ps:
        s = ps.pop(); c = {s}; q = [s]
        while q:
            for r in nbr[q.pop()]:
                if r in ps: ps.discard(r); c.add(r); q.append(r)
        out.append(c)
    return sorted(out, key=lambda c: -len(c))
def unit(p):  # prowincja razem z calym stanem
    return set(st[p2s[p]]['prov']) if p in p2s else {p}
for it in range(200):
    bad = [f for f in naval if naval[f] and len(comps(members(f))) > 1]
    if not bad: break
    f = bad[0]; cs = comps(members(f)); main = cs[0]; done = False
    for c in cs[1:]:
        # A: morska prowincja innego regionu stykajaca c i main
        for s in sorted({q for p in c for q in nbr[p] if q in sea and reg[q] != f}, key=lambda q: -sum(nbr[q][x] for x in c)):
            if not any(x in main for x in nbr[s]): continue
            f2 = reg[s]
            if len(comps(members(f2) - {s})) > len(comps(members(f2))): continue
            reg[s] = f; done = True; print('most', s, f2, '->', f); break
        if done: break
        # B: caly kawalek (ze stanami) do sasiedniego regionu
        grp = set().union(*(unit(p) for p in c))
        bord = Counter()
        for p in grp:
            for q, n in nbr[p].items():
                if q not in grp and reg.get(q, f) != f and naval.get(reg[q]): bord[reg[q]] += n
        if bord:
            f2 = bord.most_common(1)[0][0]
            for p in grp: reg[p] = f2
            print('kawalek', len(grp), f, '->', f2); done = True; break
    if not done: print('nie umiem', f); break
print('rozbite:', [f for f in naval if naval[f] and len(comps(members(f))) > 1])
bads = [s for s in mu_states if len({reg[p] for p in st[s]['prov']}) > 1]
print('stany w wielu regionach:', bads)
moved = {p for p in reg if reg[p] != reg0[p]}
byf = defaultdict(lambda: ([], []))
for p in moved: byf[reg0[p]][0].append(p); byf[reg[p]][1].append(p)
for f, (rem, add) in byf.items():
    raw = open(os.path.join(rd, f), 'rb').read(); t = raw.decode('utf-8-sig')
    m_ = re.search(r'(provinces\s*=\s*\{)([^}]*)(\})', t); body = m_.group(2)
    for p in rem: body = re.sub(r'(?<!\d)%d(?!\d)' % p, '', body, count=1)
    core = body.rstrip(); tail = body[len(core):] or ' '
    body = core + (' ' + ' '.join(map(str, add)) if add else '') + tail
    t = t[:m_.start(2)] + body + t[m_.end(2):]
    open(os.path.join(rd, f), 'wb').write((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'') + t.encode('utf-8'))
print('przeniesione prowincje:', len(moved))
