"""Po zalaniu: unitstacks, buildings, stan 452. Uzycie: fix.py MOD"""
import os, re, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nd import erode
Image.MAX_IMAGE_PIXELS = None
MOD = sys.argv[1]; M = lambda *p: os.path.join(MOD, *p)
LAKE = 7148
img = np.array(Image.open(M('map', 'provinces.bmp')).convert('RGB'))
H, W = img.shape[:2]
packed = (img[..., 0].astype(np.int64) << 16) | (img[..., 1].astype(np.int64) << 8) | img[..., 2]
hm = np.array(Image.open(M('map', 'heightmap.bmp')))
c2id = {}
for ln in open(M('map', 'definition.csv'), encoding='latin-1'):
    a = ln.strip('\r\n').split(';')
    if len(a) >= 8 and a[0].isdigit(): c2id[(int(a[1]) << 16) | (int(a[2]) << 8) | int(a[3])] = int(a[0])
X0, Y0, X1, Y1 = 3171, 855, 3351, 985
ids = np.vectorize(lambda v: c2id.get(int(v), -1))(packed[Y0:Y1, X0:X1])
CHANGED = [1071, 1143, 10061, 10127, 10869, 11910, 12091, 12764]
STATES = {452: [7079, 9989, 10061, 11910, 11967, 5078, 12033, 12091],
          552: [1143, 2064, 7216, 10127, 10869, 10907, 12099, 12733, 12764, 12816],
          447: [1071, 4076, 4145, 7091, 7164, 10073, 11964]}
p2s = {p: s for s, ps in STATES.items() for p in ps}
def prov_at(xs, zs):
    gx, gy = int(round(float(xs))), int(round(H - 1 - float(zs)))
    return c2id.get(int(packed[gy, gx]), -1)
_inner = {}
def interior(pid, k=0):
    if pid not in _inner:
        m = np.zeros((H, W), bool); m = packed == [c for c, v in c2id.items() if v == pid][0]
        ys, xs = np.nonzero(m); cy, cx = ys.mean(), xs.mean()
        last = m
        while True:
            e = erode(last)
            if not e.any(): break
            last = e
        pts = np.argwhere(last); pts = pts[np.argsort(((pts - (cy, cx)) ** 2).sum(1))]
        _inner[pid] = pts
    pts = _inner[pid]; y, x = pts[k % len(pts)]
    return '%.2f;%.2f;%.2f' % (x, hm[y, x] / 10.0, H - 1 - y)

# unitstacks
us = open(M('map', 'unitstacks.txt'), 'rb').read().decode('latin-1').split('\r\n')
out = []; moved = removed = 0
for ln in us:
    a = ln.split(';')
    if len(a) == 7 and a[0].isdigit():
        p = int(a[0])
        if p == LAKE: removed += 1; continue
        if p in CHANGED and prov_at(a[2], a[4]) != p:
            a[2:5] = interior(p, int(a[1])).split(';'); moved += 1; ln = ';'.join(a)
    out.append(ln)
open(M('map', 'unitstacks.txt'), 'wb').write('\r\n'.join(out).encode('latin-1'))
print('unitstacks: usuniete', removed, 'przesuniete', moved)

# buildings
PP = ('bunker', 'supply_node', 'special_project_facility_spawn')
bl = open(M('map', 'buildings.txt'), 'rb').read().decode('latin-1').split('\r\n')
out, have, log = [], set(), []
for i, ln in enumerate(bl):
    a = ln.split(';')
    if len(a) == 7 and a[0].isdigit() and int(a[0]) in STATES:
        sid = int(a[0]); p = prov_at(a[2], a[4])
        if a[1] in PP and p2s.get(p) == sid:
            if (p, a[1]) in have and p in CHANGED:
                log.append(('usun', sid, a[1], p)); continue
            have.add((p, a[1]))
        elif a[1] in PP and p == LAKE:
            log.append(('usun', sid, a[1], p)); continue
        elif p == LAKE:
            big = max(STATES[sid], key=lambda q: (packed == [c for c, v in c2id.items() if v == q][0]).sum())
            a[2:5] = interior(big, 7 + i).split(';'); ln = ';'.join(a); log.append(('przesun', sid, a[1], p))
    out.append(ln)
for sid, ps in STATES.items():
    for p in ps:
        for k, t in enumerate(PP):
            if (p, t) not in have:
                out.insert(len(out) - (out[-1] == ''), ';'.join([str(sid), t, interior(p, k + 1), '0.00', '0'])); log.append(('dodaj', sid, t, p))
open(M('map', 'buildings.txt'), 'wb').write('\r\n'.join(out).encode('latin-1'))
for l in log: print(' ', *l)

# stan 452
f = M('history', 'states', '452-Marsa Matruh.txt'); raw = open(f, 'rb').read()
t = raw.replace(b' 12091 7148 ', b' 12091 ')
assert t != raw; open(f, 'wb').write(t)
