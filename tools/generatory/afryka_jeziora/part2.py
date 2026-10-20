"""Czesc 2: unitstacks, buildings, supply_nodes, railways, stany, regiony."""
import os, re, json
import numpy as np
from collections import Counter
from PIL import Image
from common import *
from nd import erode
M = lambda *p: os.path.join(MOD, *p)
z = np.load('plan.npz'); I = z['I']; X0, Y0 = [int(v) for v in z['off']]
new = np.load('final_new.npy'); h, w = new.shape
lake_ids = set(int(v) for v in z['lake_ids']); drown = set(int(v) for v in z['drown'])
changed = set(json.load(open('changed.json'))['changed'])
img, ids, defs = load_map()          # juz po zapisie mapy
H, W = ids.shape
assert (ids[Y0:Y0+h, X0:X0+w] == new).all()
hm = np.array(Image.open(M('map', 'heightmap.bmp')))
st = load_states(); p2s = {p: s for s, d in st.items() for p in d['prov']}
land_changed = {p for p in changed if p not in lake_ids}
aff_states = sorted({p2s[p] for p in changed if p in p2s})

def prov_at(xs, zs):
    gx, gy = int(round(float(xs))), int(round(H - 1 - float(zs)))
    return int(ids[gy, gx])

_inner = {}
def interior(pid, k=0):
    if pid not in _inner:
        m = ids == pid; ys, xs = np.nonzero(m)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        sm = m[y0:y1, x0:x1]; pad = np.zeros((sm.shape[0] + 2, sm.shape[1] + 2), bool); pad[1:-1, 1:-1] = sm
        last = pad
        while True:
            e = erode(last)
            if not e.any(): break
            last = e
        pts = np.argwhere(last) - 1 + (y0, x0)
        c = np.array([ys.mean(), xs.mean()]); pts = pts[np.argsort(((pts - c) ** 2).sum(1))]
        _inner[pid] = pts
    pts = _inner[pid]; y, x = pts[k % len(pts)]
    return '%.2f;%.2f;%.2f' % (x, hm[y, x] / 10.0, H - 1 - y)

# 1. unitstacks
us = open(M('map', 'unitstacks.txt'), 'rb').read().decode('latin-1').split('\r\n')
out = []; rm = mv = 0
for ln in us:
    a = ln.split(';')
    if len(a) == 7 and a[0].isdigit():
        p = int(a[0])
        if p in drown: rm += 1; continue
        if p in land_changed and prov_at(a[2], a[4]) != p:
            a[2:5] = interior(p, int(a[1])).split(';'); ln = ';'.join(a); mv += 1
    out.append(ln)
open(M('map', 'unitstacks.txt'), 'wb').write('\r\n'.join(out).encode('latin-1'))
print('unitstacks usuniete', rm, 'przesuniete', mv)

# 2. buildings
PP = ('bunker', 'supply_node', 'special_project_facility_spawn')
bl = open(M('map', 'buildings.txt'), 'rb').read().decode('latin-1').split('\r\n')
newprov = {s: [p for p in st[s]['prov'] if p not in drown] for s in aff_states}
np2s = {p: s for s, ps in newprov.items() for p in ps}
size = lambda p: int((ids == p).sum())
out, have, cnt = [], set(), Counter()
for i, ln in enumerate(bl):
    a = ln.split(';')
    if len(a) == 7 and a[0].isdigit() and int(a[0]) in newprov:
        sid = int(a[0]); p = prov_at(a[2], a[4])
        if a[1] in PP and np2s.get(p) == sid:
            if (p, a[1]) in have and p in land_changed:
                cnt['usun dubel'] += 1; continue
            have.add((p, a[1]))
        elif a[1] in PP and p in lake_ids:
            cnt['usun PP z wody'] += 1; continue
        elif p in lake_ids:
            big = max(newprov[sid], key=size)
            a[2:5] = interior(big, 7 + i).split(';'); ln = ';'.join(a); cnt['przesun z wody'] += 1
    out.append(ln)
tail = out[-1] == ''
if tail: out.pop()
for sid, ps in newprov.items():
    for p in ps:
        for k, t in enumerate(PP):
            if (p, t) not in have:
                out.append(';'.join([str(sid), t, interior(p, k + 1), '0.00', '0'])); cnt['dodaj ' + t] += 1
if tail: out.append('')
open(M('map', 'buildings.txt'), 'wb').write('\r\n'.join(out).encode('latin-1'))
print('buildings', dict(cnt))

# 3. supply_nodes
sn = open(M('map', 'supply_nodes.txt'), 'rb').read().decode('latin-1')
eol = '\r\n' if '\r\n' in sn else '\n'
keep, rmn = [], []
for ln in sn.split(eol):
    a = ln.split()
    if len(a) == 2 and int(a[1]) in drown:
        rmn.append(int(a[1])); continue
    keep.append(ln)
open(M('map', 'supply_nodes.txt'), 'wb').write(eol.join(keep).encode('latin-1'))
print('supply nodes usuniete', rmn)

# 4. railways: ciecie na zatopionych i na parach, ktore przestaly sie stykac
A = np.concatenate([ids[:-1].ravel(), ids[:, :-1].ravel()]); B = np.concatenate([ids[1:].ravel(), ids[:, 1:].ravel()])
k = A != B; adj = set(zip(A[k].tolist(), B[k].tolist())); adj |= {(b, a) for a, b in adj}
for row in open(M('map', 'adjacencies.csv'), encoding='latin-1'):
    a = row.split(';')
    if len(a) > 3 and a[0].isdigit() and a[1].isdigit():
        adj.add((int(a[0]), int(a[1]))); adj.add((int(a[1]), int(a[0])))
rw = open(M('map', 'railways.txt'), 'rb').read().decode('latin-1')
eol2 = '\r\n' if '\r\n' in rw else '\n'
outr = []; cut = []
for ln in rw.split(eol2):
    a = ln.split()
    if len(a) < 3:
        outr.append(ln); continue
    lvl, ps = a[0], [int(x) for x in a[2:]]
    segs, cur = [], ([ps[0]] if ps[0] not in drown else [])
    for q in ps[1:]:
        if q in drown or not cur or (cur[-1], q) not in adj:
            if len(cur) >= 2: segs.append(cur)
            cur = [] if q in drown else [q]
        else:
            cur.append(q)
    if len(cur) >= 2: segs.append(cur)
    if len(segs) != 1 or segs[0] != ps: cut.append(ps)
    for s in segs: outr.append('%s %d %s ' % (lvl, len(s), ' '.join(map(str, s))))
open(M('map', 'railways.txt'), 'wb').write(eol2.join(outr).encode('latin-1'))
print('railways przyciete linie', len(cut))

# 5. stany
for s in aff_states:
    d = st[s]; t = d['raw'].decode('utf-8-sig')
    m = re.search(r'provinces\s*=\s*\{([^}]*)\}', t)
    rem = [p for p in d['prov'] if p in drown]
    if not rem: continue
    body = m.group(1)
    for p in rem:
        body = re.sub(r'(?<!\d)%d(?!\d)' % p, '', body)
    body = re.sub(r'[ \t]{2,}', ' ', body)
    t = t[:m.start(1)] + body + t[m.end(1):]
    data = t.encode('utf-8')
    if d['raw'].startswith(b'\xef\xbb\xbf'): data = b'\xef\xbb\xbf' + data
    open(M('history', 'states', d['file']), 'wb').write(data)
    print('stan', s, d['file'], 'bez', rem, '(z gry)' if d['base'] == GAME else '')

# 6. regiony: nowe id do regionu wiekszosci pikseli pod spodem
rdir = M('map', 'strategicregions'); reg = {}; rfiles = {}
for f in os.listdir(rdir):
    raw = open(os.path.join(rdir, f), 'rb').read(); rfiles[f] = raw
    t = nocom(raw.decode('utf-8-sig'))
    mm = re.search(r'provinces\s*=\s*\{([^}]*)\}', t)
    for p in mm.group(1).split(): reg[int(p)] = f
newids = sorted(p for p in lake_ids if p not in reg)
add = {}
for p in newids:
    under = Counter(int(v) for v in I[new == p])
    rc = Counter()
    for q, n in under.items():
        if q in reg: rc[reg[q]] += n
    f = rc.most_common(1)[0][0]; add.setdefault(f, []).append(p)
for f, ps in add.items():
    raw = rfiles[f]; bom = raw.startswith(b'\xef\xbb\xbf'); t = raw.decode('utf-8-sig')
    mm = re.search(r'provinces\s*=\s*\{', t)
    t = t[:mm.end()] + '\n\t\t' + ' '.join(map(str, ps)) + ' ' + t[mm.end():]
    open(os.path.join(rdir, f), 'wb').write((b'\xef\xbb\xbf' if bom else b'') + t.encode('utf-8'))
    print('region', f, '+', ps)
assert set(newids) == set(sum(add.values(), []))
json.dump({'cut_rail': cut}, open('cut_rail.json', 'w'))
