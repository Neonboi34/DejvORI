import numpy as np
from collections import Counter
from common import *
from bmpraw import Bmp
from nd import dilate
pb = Bmp(os.path.join(MOD, 'map', 'provinces.bmp')); pix = pb.pixels()
img, ids, defs = load_map(); H, W = ids.shape
st = load_states(); mu = {p for s, d in st.items() if d['owner'] in MU_TAGS for p in d['prov']}
L = set(np.unique(ids[:, :60]).tolist()); R = set(np.unique(ids[:, -60:]).tolist())
cross = sorted((L & R) & mu)
print('przez szew:', cross)
X0, w = 4900, 2450; XS = (X0 + np.arange(w)) % W
win = ids[:, XS]; side = (XS < 2816)[None, :].repeat(H, 0)
for p in cross:
    m = win == p; a, b = m & side, m & ~side
    small = a if a.sum() < b.sum() else b
    d = dilate(small) & ~small & (side == side[tuple(np.argwhere(small)[0])])
    nb = [int(q) for q in win[d] if int(q) in mu and int(q) != p and int(q) not in cross]
    tgt = Counter(nb).most_common(1)[0][0]
    c = tuple(int(v) for v in defs[tgt][1:4])
    ys, xs = np.nonzero(small); pix[ys, XS[xs]] = c
    print(p, int(small.sum()), 'px ->', tgt)
pb.put(pix); pb.save()
