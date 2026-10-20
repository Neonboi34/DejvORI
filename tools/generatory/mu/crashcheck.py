"""Warunki crasha z error.log: coastal bez portu w nudgerze, za duzy box prowincji."""
import os, numpy as np
from collections import defaultdict
from common import *
img, ids, defs = load_map(); H, W = ids.shape
order = np.argsort(ids.ravel()); vals = ids.ravel()[order]
uv, starts = np.unique(vals, return_index=True); ends = np.r_[starts[1:], len(vals)]
box = {}
for p, s0, e0 in zip(uv, starts, ends):
    yy, xx = np.divmod(order[s0:e0], W); box[int(p)] = (xx.max() - xx.min(), yy.max() - yy.min())
ref = {}
if os.path.exists('box_vanilla.npy'): ref = np.load('box_vanilla.npy', allow_pickle=True).item()
big = sorted(((bw, bh, p) for p, (bw, bh) in box.items()), reverse=True)[:8]
print('najszersze prowincje (szer, wys, id):', big)
port = defaultdict(int)
for ln in open(os.path.join(MOD, 'map', 'buildings.txt'), encoding='latin-1'):
    a = ln.strip().split(';')
    if len(a) == 7 and a[1] == 'naval_base_spawn':
        gx, gy = int(round(float(a[2]))) % W, int(round(H - 1 - float(a[4])))
        port[int(ids[gy, gx])] += 1
miss = [p for p in defs if defs[p][4] == 'land' and defs[p][5] == 'true' and not port.get(p)]
print('coastal bez naval_base_spawn:', len(miss), miss[:30])
