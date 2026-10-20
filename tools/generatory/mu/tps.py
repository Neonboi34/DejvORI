import numpy as np, json
from PIL import Image, ImageDraw
from nd import dilate, erode, flood
P = {'Hawaii': ((286.7, 438.8), (6015, 1018)), 'Ladrones': ((293.9, 201.7), (5085, 1135)),
     'Aurorai': ((383.5, 321.8), (5412, 1646)), 'Fiji': ((425.7, 308.5), (5588, 1684)),
     'Samoa': ((427.1, 409.0), (5748, 1619)), 'Tahiti': ((446.6, 463.8), (6064, 1667)),
     'Easter': ((489.0, 628.3), (7023, 1701))}
src = np.array([[v[0][1], v[0][0]] for v in P.values()], float)  # (x, y)
dst = np.array([v[1] for v in P.values()], float)
LAM = 50.0
def U(r): return np.where(r > 0, r * r * np.log(r + 1e-12), 0)
n = len(src)
K = U(np.hypot(*(src[:, None] - src[None]).transpose(2, 0, 1))) + LAM * np.eye(n)
Pm = np.hstack([np.ones((n, 1)), src])
L = np.zeros((n + 3, n + 3)); L[:n, :n] = K; L[:n, n:] = Pm; L[n:, :n] = Pm.T
sol = np.linalg.solve(L, np.vstack([dst, np.zeros((3, 2))]))
def warp(pts):
    r = np.hypot(*(pts[:, None] - src[None]).transpose(2, 0, 1))
    return U(r) @ sol[:n] + np.hstack([np.ones((len(pts), 1)), pts]) @ sol[n:]
for k, s, d in zip(P, src, dst): print(k, np.round(warp(s[None])[0] - d, 1))
m = np.load('book_mask.npy'); band = np.load('book_band.npy')
H, W = 2048, 5632; WR = 2 * W
sub = np.array([(dy, dx) for dy in (-.25, .25) for dx in (-.25, .25)])
def project(mask):
    ys, xs = np.nonzero(mask)
    pts = (np.stack([xs, ys], 1)[:, None, :] + sub[None, :, ::-1]).reshape(-1, 2).astype(float)
    q = warp(pts)
    out = np.zeros((H, WR), bool)
    X = np.round(q[:, 0]).astype(int); Y = np.round(q[:, 1]).astype(int)
    ok = (Y >= 0) & (Y < H) & (X >= 0) & (X < WR); out[Y[ok], X[ok]] = True
    # rozciagniecie ~4.5x: zalatanie dziur
    for _ in range(3): out = dilate(out)
    for _ in range(3): out = erode(out)
    return out
MU = project(m); BAND = project(band) & MU
print('Mu px', MU.sum(), 'pasmo', BAND.sum(), 'bbox x', np.nonzero(MU)[1].min(), np.nonzero(MU)[1].max(), 'y', np.nonzero(MU)[0].min(), np.nonzero(MU)[0].max())
np.save('MU_roll.npy', MU); np.save('BAND_roll.npy', BAND)
json.dump({'src': src.tolist(), 'sol': sol.tolist()}, open('tps.json', 'w'))
