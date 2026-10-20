import numpy as np
from PIL import Image
from common import *
ids = np.load('ids0.npy'); _, _, defs = load_map() if False else (None, None, None)
import re
defs = {}
for ln in open(os.path.join(MOD, 'map', 'definition.csv'), encoding='latin-1'):
    a = ln.strip().split(';')
    if len(a) >= 8 and a[0].isdigit(): defs[int(a[0])] = a
W = 5632
R = np.concatenate([ids, ids], 1)
X0, X1, Y0, Y1 = 4750, 7350, 600, 1950
sub = R[Y0:Y1, X0:X1]
u, inv = np.unique(sub, return_inverse=True); inv = inv.reshape(sub.shape)
land = np.array([defs[p][4] == 'land' for p in u])[inv]
MU = np.load('MU_roll.npy')[Y0:Y1, X0:X1]; B = np.load('BAND_roll.npy')[Y0:Y1, X0:X1]
v = np.zeros(sub.shape + (3,), np.uint8); v[:] = (25, 35, 80); v[land] = (200, 190, 150)
v[MU] = (v[MU] * 0.4 + np.array([60, 170, 60]) * 0.6).astype(np.uint8)
v[B] = (v[B] * 0.4 + np.array([150, 90, 40]) * 0.6).astype(np.uint8)
v[MU & land] = (255, 60, 60)
Image.fromarray(v).resize((1300, 675)).save('mu_ov.png')
