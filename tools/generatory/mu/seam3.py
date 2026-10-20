import numpy as np
from common import *
from bmpraw import Bmp
pb = Bmp(os.path.join(MOD, 'map', 'provinces.bmp')); pix = pb.pixels()
img, ids, defs = load_map(); H, W = ids.shape
st = load_states(); mu = {p for s, d in st.items() if d['owner'] in MU_TAGS for p in d['prov']}
col = {p: tuple(int(v) for v in defs[p][1:4]) for p in defs}
for it in range(10):
    s = np.stack([ids[:, -1], ids[:, 0]], 1)
    a, b, c, d = s[:-1, 0], s[:-1, 1], s[1:, 0], s[1:, 1]
    rows = np.nonzero((a != b) & (a != c) & (a != d) & (b != c) & (b != d) & (c != d))[0]
    print('runda', it, 'X na szwie', len(rows))
    if not len(rows): break
    for y in rows:
        cells = [(y, W - 1), (y, 0), (y + 1, W - 1), (y + 1, 0)]
        for (py, px) in cells:
            p = int(ids[py, px])
            if p not in mu: continue
            # zamien na sasiada w tej samej kolumnie (gora/dol), o ile tez Mu
            oy = py + 1 if py == y else py - 1
            q = int(ids[oy, px])
            if q in mu and q != p:
                ids[py, px] = q; pix[py, px] = col[q]; break
pb.put(pix); pb.save()
