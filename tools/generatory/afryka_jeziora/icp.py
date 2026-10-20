import numpy as np, sys
from PIL import Image, ImageDraw
sys.setrecursionlimit(10000)
from nd import flood, erode
A=np.load('img_land.npy'); B=np.load('hoi_afr.npy')
# wypelnij jeziora/dziury: land | blue; hoi: wypelnienie dziur przez flood tla
def main(m, seed, mad):
    out = flood(m, seed)
    if mad: out |= flood(m, mad)
    # wypelnij dziury
    bgm = flood(~out, (0, 0)); return ~bgm
Am = main(A, (300, 300), (520, 570))
Bm = main(B, (600, 600), (930, 1120))
def edge(m): return np.argwhere(m & ~erode(m)).astype(float)
ea, eb = edge(Am), edge(Bm)
rng = np.random.default_rng(0)
ea = ea[rng.choice(len(ea), min(3000, len(ea)), replace=False)]
eb = eb[rng.choice(len(eb), min(5000, len(eb)), replace=False)]
def feats(p):  # p: (y,x)
    y, x = p[:, 0], p[:, 1]
    return np.stack([np.ones_like(x), x, y, x*x, x*y, y*y, x**3, y**3, x*x*y, x*y*y], 1)
ya, xa = np.nonzero(Am); yb, xb = np.nonzero(Bm)
# start: bbox
sx = (xb.max()-xb.min())/(xa.max()-xa.min()); sy = (yb.max()-yb.min())/(ya.max()-ya.min())
init = np.stack([ (ea[:,0]-ya.min())*sy+yb.min(), (ea[:,1]-xa.min())*sx+xb.min()],1)
# normalizacja
na = lambda p: p/700.0
cur = init.copy()
def nn(p, q):
    d = np.empty(len(p), int); dist = np.empty(len(p))
    for i in range(0, len(p), 500):
        dd = ((p[i:i+500, None, :]-q[None])**2).sum(-1); d[i:i+500] = dd.argmin(1); dist[i:i+500] = np.sqrt(dd.min(1))
    return d, dist
for it in range(40):
    idx, dist = nn(cur, eb)
    keep = dist < np.percentile(dist, 90)
    deg = 6 if it < 10 else 10
    F = feats(na(ea))[:, :deg]
    tgt = eb[idx]
    # symetrycznie: tez z B do A
    idx2, dist2 = nn(eb, cur); keep2 = dist2 < np.percentile(dist2, 90)
    F2 = feats(na(ea[idx2]))[:, :deg]
    FF = np.vstack([F[keep], F2[keep2]]); TT = np.vstack([tgt[keep], eb[keep2]])
    coef, *_ = np.linalg.lstsq(FF, TT, rcond=None)
    cur = feats(na(ea))[:, :deg] @ coef
    if it % 5 == 4: print(it, 'sredni blad px', dist[keep].mean())
np.save('coef.npy', coef); open('deg.txt','w').write(str(deg))
# podglad: kontur obrazka na hoi
im = Image.fromarray((Bm*120).astype(np.uint8)).convert('RGB'); dr = ImageDraw.Draw(im)
for y, x in cur: dr.point((x, y), fill=(255, 0, 0))
blue = np.argwhere(np.load('img_blue.npy')).astype(float)
pb = feats(na(blue))[:, :deg] @ coef
for y, x in pb[::3]: dr.point((x, y), fill=(0, 120, 255))
im.save('fit.png')
