"""Zalewa Depresje Katary (jezioro = prowincja 7148). Uzycie: lake.py MOD [apply]"""
import os, re, sys, shutil
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nd import flood, opening, erode
Image.MAX_IMAGE_PIXELS = None
MOD = sys.argv[1]; APPLY = len(sys.argv) > 2 and sys.argv[2] == 'apply'
M = lambda *p: os.path.join(MOD, *p)
LAKE = 7148
S552 = {1143, 2064, 7216, 10127, 10869, 10907, 12099, 12733, 12764, 12816}
img = np.array(Image.open(M('map', 'provinces.bmp')).convert('RGB'))
H, W = img.shape[:2]
packed = (img[..., 0].astype(np.int64) << 16) | (img[..., 1].astype(np.int64) << 8) | img[..., 2]
hm = np.array(Image.open(M('map', 'heightmap.bmp')))
defs, c2id = {}, {}
for ln in open(M('map', 'definition.csv'), encoding='latin-1'):
    a = ln.strip('\r\n').split(';')
    if len(a) >= 8 and a[0].isdigit():
        defs[int(a[0])] = a; c2id[(int(a[1]) << 16) | (int(a[2]) << 8) | int(a[3])] = int(a[0])
X0, Y0, X1, Y1 = 3191, 875, 3331, 965
sub = packed[Y0:Y1, X0:X1]
ids = np.vectorize(lambda v: c2id.get(int(v), -1))(sub)
h, w = ids.shape
sd = (65 - 30, 105 - 60)
m = flood(hm[Y0:Y1, X0:X1] <= 96, sd); m = opening(m, 2); m = flood(m, sd)
assert all(defs[p][4] == 'land' for p in np.unique(ids[m]))
new = ids.copy()
new[m] = LAKE
# resztki 7148 -> najblizsi sasiedzi (ladowi)
rest = (ids == LAKE) & ~m
while rest.any():
    for y, x in np.argwhere(rest):
        nb = [new[ny, nx] for ny, nx in ((y+1, x), (y-1, x), (y, x+1), (y, x-1))
              if 0 <= ny < h and 0 <= nx < w and not rest[ny, nx] and new[ny, nx] != LAKE]
        if nb:
            new[y, x] = max(set(nb), key=nb.count); rest[y, x] = False
changed = set(np.unique(ids[new != ids]).tolist()) | set(np.unique(new[new != ids]).tolist())
print('zmienione prowincje', sorted(changed), 'jezioro px', (new == LAKE).sum())
# spojnosc
def comps(mask):
    seen = np.zeros_like(mask); out = []
    for y, x in np.argwhere(mask):
        if not seen[y, x]:
            c = flood(mask, (y, x)); seen |= c; out.append(c)
    return out
for p in sorted(changed):
    cs = comps(new == p)
    print('  %5d px %4d -> %4d  kawalki %d' % (p, (ids == p).sum(), (new == p).sum(), len(cs)))
    if len(cs) > 1:
        cs.sort(key=lambda c: -c.sum())
        for c in cs[1:]:
            # mala wysepka: dolaczyc do sasiada
            ys, xs = np.nonzero(dilate_ := (np.roll(c, 1, 0) | np.roll(c, -1, 0) | np.roll(c, 1, 1) | np.roll(c, -1, 1)) & ~c)
            nb = [new[y, x] for y, x in zip(ys, xs) if new[y, x] not in (p, LAKE)]
            same = [q for q in nb if q in S552] or nb
            tgt = max(set(same), key=same.count); new[c] = tgt
            print('     wysepka %d px -> %d' % (c.sum(), tgt))
# X-crossing (4 rozne w kwadracie 2x2)
a, b, c, d = new[:-1, :-1], new[:-1, 1:], new[1:, :-1], new[1:, 1:]
x4 = (a != b) & (a != c) & (a != d) & (b != c) & (b != d) & (c != d)
print('X-crossing:', np.argwhere(x4).tolist())
lake = new == LAKE
lakeN = set(); 
for y, x in np.argwhere(lake):
    for ny, nx in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
        if new[ny, nx] != LAKE: lakeN.add(int(new[ny, nx]))
print('sasiedzi jeziora', sorted(lakeN), [defs[p][4] for p in sorted(lakeN)])
np.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'new_ids.npy'), new)
if not APPLY: raise SystemExit('na sucho')

def save_bmp(arr, path, mode=None, pal=None):
    tmp = path + '.tmp.bmp'
    im = Image.fromarray(arr, mode) if mode else Image.fromarray(arr)
    if pal: im.putpalette(pal)
    im.save(tmp)
    data = open(tmp, 'rb').read(); os.remove(tmp)
    with open(path, 'r+b') as f: f.write(data); f.truncate()

# 1. provinces.bmp
lc = [int(v) for v in defs[LAKE][1:4]]
id2c = {v: k for k, v in c2id.items()}
for y, x in np.argwhere(new != ids):
    c = id2c[int(new[y, x])]; img[Y0 + y, X0 + x] = ((c >> 16) & 255, (c >> 8) & 255, c & 255)
save_bmp(img, M('map', 'provinces.bmp'), 'RGB')
# 2. definition
raw = open(M('map', 'definition.csv'), 'rb').read().decode('latin-1')
raw2 = re.sub(r'(?m)^7148;89;132;91;land;false;desert;5', '7148;89;132;91;lake;false;lakes;0', raw)
assert raw2 != raw
open(M('map', 'definition.csv'), 'wb').write(raw2.encode('latin-1'))
# 3. heightmap: brzeg 93, w glab do 87
dist = np.zeros((h, w), int); cur = lake.copy(); k = 0
while cur.any():
    dist[cur] = k; cur = erode(cur); k += 1
hs = hm[Y0:Y1, X0:X1].copy()
hs[lake] = np.maximum(87, 93 - dist[lake]).astype(hs.dtype)
hm2 = hm.copy(); hm2[Y0:Y1, X0:X1] = hs
src = Image.open(M('map', 'heightmap.bmp'))
save_bmp(hm2, M('map', 'heightmap.bmp'), 'L')
# 4. rivers: bez pikseli na wodzie
riv = Image.open(M('map', 'rivers.bmp')); pal = riv.getpalette(); r = np.array(riv)
rs = r[Y0:Y1, X0:X1]; print('rzeka w jeziorze px', int((rs[lake] < 254).sum()))
rs[lake] = 255; r[Y0:Y1, X0:X1] = rs
save_bmp(r, M('map', 'rivers.bmp'), 'P', pal)
