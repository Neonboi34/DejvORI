import numpy as np, json
# znane: (x, z) z unitstacks, (lat, lon360)
K = {'Saipan': (5085, 911, 15.2, 145.75), 'Honolulu': (383, 1028, 21.3, 202.14), 'Hilo': (435, 989, 19.7, 204.9),
     'Apia': (116, 427, -13.83, 188.24), 'Suva': (5579, 363, -18.14, 178.44), 'HangaRoa': (1391, 345, -27.15, 250.57),
     'PagoPago': (140, 422, -14.28, 189.3), 'PortVila': (5428, 393, -17.73, 168.32), 'Truk': (5176, 769, 7.45, 151.85),
     'Tarawa': (5507, 668, 1.45, 172.98), 'Yap': (4957, 799, 9.51, 138.13), 'Wake': (5406, 963, 19.28, 166.65),
     'Midway': (32, 1117, 28.2, 182.63)}
H, W = 2048, 5632
X = np.array([v[0] + (W if v[0] < 2816 else 0) for v in K.values()], float)
Y = np.array([H - 1 - v[1] for v in K.values()], float)
lat = np.array([v[2] for v in K.values()]); lon = np.array([v[3] for v in K.values()])
F = np.stack([np.ones_like(lon), lon, lat, lat ** 2, lat ** 3], 1)
cx, *_ = np.linalg.lstsq(F[:, :3], X, rcond=None); cy, *_ = np.linalg.lstsq(F, Y, rcond=None)
print('blad x', np.abs(F[:, :3] @ cx - X).round(1)); print('blad y', np.abs(F @ cy - Y).round(1))
def ll2px(la, lo):
    f = np.array([1, lo, la, la ** 2, la ** 3]); return float(f[:3] @ cx), float(f @ cy)
# kropki w obrazku (y, x) i realne (lat, lon360)
D = {'Hawaii': ((286.7, 438.8), (19.7, 204.5)), 'Ladrones': ((293.9, 201.7), (15.2, 145.7)),
     'Panape': ((348.0, 289.2), (6.9, 158.2)), 'Aurorai': ((383.5, 321.8), (-15.2, 168.1)),
     'Fiji': ((425.7, 308.5), (-17.7, 178.0)), 'Ninafou': ((420.2, 370.1), (-15.6, 184.4)),
     'Samoa': ((427.1, 409.0), (-13.8, 188.0)), 'Tonga': ((446.6, 342.4), (-21.2, 184.8)),
     'Tahiti': ((446.6, 463.8), (-17.65, 210.6)), 'Mangaia': ((470.3, 445.4), (-21.9, 202.1)),
     'Marquesas': ((410.8, 505.0), (-9.0, 220.5)), 'Easter': ((489.0, 628.3), (-27.1, 250.6))}
src = np.array([v[0] for v in D.values()]); dst = np.array([ll2px(*v[1]) for v in D.values()])
A = np.stack([np.ones(len(src)), src[:, 1], src[:, 0]], 1)
ax, *_ = np.linalg.lstsq(A, dst[:, 0], rcond=None); ay, *_ = np.linalg.lstsq(A, dst[:, 1], rcond=None)
res = np.hypot(A @ ax - dst[:, 0], A @ ay - dst[:, 1])
for k, r in zip(D, res): print('%-10s blad %.0f px' % (k, r))
json.dump({'ax': ax.tolist(), 'ay': ay.tolist(), 'cx': cx.tolist(), 'cy': cy.tolist()}, open('geo.json', 'w'))
