"""Naprawa po error.log: X crossing (4 prowincje w jednym rogu) i stany w dwoch regionach. Uzycie: afg_fix.py MOD"""
import os, re, sys
from collections import deque
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
MOD = sys.argv[1]
M = lambda *p: os.path.join(MOD, *p)

# 1. regiony: caly stan w jednym regionie
MOVE = [13479, 13466, 13474, 13480]
SRC, DST = M('map', 'strategicregions', '162-Afghanistan Area.txt'), M('map', 'strategicregions', '289-Southern Afghanistan.txt')
def edit(path, fn):
    raw = open(path, 'rb').read(); bom = raw.startswith(b'\xef\xbb\xbf')
    t = raw.decode('utf-8-sig')
    m = re.search(r'provinces\s*=\s*\{([^}]*)\}', t)
    t = t[:m.start(1)] + fn(m.group(1)) + t[m.end(1):]
    open(path, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + t.encode('utf-8'))
def drop(s):
    for p in MOVE:
        assert re.search(r'(?<!\d)%d(?!\d)' % p, s)
        s = re.sub(r'(?<!\d)%d (?!\d)' % p, '', s, count=1)
    return s
edit(SRC, drop)
edit(DST, lambda s: s.rstrip() + ' ' + ' '.join(map(str, MOVE)) + ' \n\t')

# 2. X crossing w oknie Afganistanu
img = np.array(Image.open(M('map', 'provinces.bmp')).convert('RGB'))
p = (img[..., 0].astype(np.int64) << 16) | (img[..., 1].astype(np.int64) << 8) | img[..., 2]
Y0, Y1, X0, X1 = 700, 1000, 3650, 4100
def crossings():
    s = p[Y0:Y1, X0:X1]
    a, b, c, d = s[:-1, :-1], s[:-1, 1:], s[1:, :-1], s[1:, 1:]
    four = (a != b) & (a != c) & (a != d) & (b != c) & (b != d) & (c != d)
    return [(y + Y0, x + X0) for y, x in np.argwhere(four)]
def connected(col):
    ys, xs = np.nonzero(p[Y0:Y1, X0:X1] == col)
    cells = set(zip(ys, xs)); start = next(iter(cells)); seen = {start}; q = deque([start])
    while q:
        y, x = q.popleft()
        for n in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
            if n in cells and n not in seen:
                seen.add(n); q.append(n)
    return len(seen) == len(cells)
print('przed:', [(x, y) for y, x in crossings()])
for _ in range(50):
    cs = crossings()
    if not cs: break
    y, x = cs[0]
    block = [(y, x), (y, x + 1), (y + 1, x), (y + 1, x + 1)]
    done = False
    # przemaluj jeden piksel na kolor sasiada z bloku, tak zeby obie prowincje zostaly spojne
    for py, px_ in block:
        for qy, qx in block:
            if (qy == py) == (qx == px_): continue  # tylko sasiad w poziomie/pionie
            old, new = p[py, px_], p[qy, qx]
            p[py, px_] = new
            if connected(old) and connected(new) and len(crossings()) < len(cs):
                done = True; break
            p[py, px_] = old
        if done: break
    if not done:
        raise SystemExit('nie umiem naprawic %d,%d' % (x, y))
print('po:', crossings())
img[..., 0] = (p >> 16) & 255; img[..., 1] = (p >> 8) & 255; img[..., 2] = p & 255
Image.fromarray(img, 'RGB').save(M('map', 'provinces.bmp'))
