"""Rzeki po zalaniu: od oryginalu z HEAD. Uzycie: rivers.py"""
import os, numpy as np
from PIL import Image
from common import *
from nd import flood, dilate
z = np.load('plan.npz'); X0, Y0 = [int(v) for v in z['off']]
new = np.load('final_new.npy'); lake_ids = set(int(v) for v in z['lake_ids'])
h, w = new.shape
lk = np.isin(new, list(lake_ids))
P = os.path.join(MOD, 'map', 'rivers.bmp')
riv = Image.open('rivers_orig.bmp'); pal = riv.getpalette(); r = np.array(riv)
rs = r[Y0:Y0+h, X0:X0+w].copy()
rs[lk] = 255
near = dilate(dilate(lk))
isr = rs < 254
def rn(y, x): return [(ny, nx) for ny, nx in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)) if 0 <= ny < h and 0 <= nx < w and isr[ny, nx]]
seen = np.zeros_like(isr); sizes = []; added = dropped = 0
for y0, x0 in np.argwhere(isr):
    if seen[y0, x0]: continue
    c = flood(isr, (y0, x0)); seen |= c
    if not (c & near).any(): continue
    n = int(c.sum())
    if n < 6:
        rs[c] = 255; dropped += 1; continue
    # znaczniki 1/2 przy jeziorze -> zwykla rzeka
    for y, x in np.argwhere(c & near & ((rs == 1) | (rs == 2))):
        nb = [rs[q] for q in rn(y, x) if rs[q] >= 3]
        rs[y, x] = nb[0] if nb else 3
    if (rs[c] == 0).any(): continue
    ends = [(y, x) for y, x in np.argwhere(c) if len(rn(y, x)) <= 1]
    ends_l = [e for e in ends if near[e]] or ends
    if ends_l: rs[ends_l[0]] = 0; added += 1; sizes.append(n)
print('usuniete okruchy', dropped, 'nowe zrodla', added, sorted(sizes))
r[Y0:Y0+h, X0:X0+w] = rs
im = Image.fromarray(r, 'P'); im.putpalette(pal); tmp = P + '.tmp.bmp'; im.save(tmp)
d = open(tmp, 'rb').read(); os.remove(tmp)
with open(P, 'r+b') as f: f.write(d); f.truncate()
