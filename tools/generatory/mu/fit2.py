import numpy as np, json
# obraz (y, x) -> HOI4 rolowane (X, Y); X' = x + 5632 dla x < 2816
P = {'Hawaii': ((286.7, 438.8), (6015, 1018)), 'Ladrones': ((293.9, 201.7), (5085, 1135)),
     'Aurorai': ((383.5, 321.8), (5412, 1646)), 'Fiji': ((425.7, 308.5), (5588, 1684)),
     'Samoa': ((427.1, 409.0), (5748, 1619)), 'Tahiti': ((446.6, 463.8), (6064, 1667)),
     'Easter': ((489.0, 628.3), (7023, 1701))}
src = np.array([v[0] for v in P.values()]); dst = np.array([v[1] for v in P.values()], float)
A = np.stack([np.ones(len(src)), src[:, 1], src[:, 0]], 1)
ax, *_ = np.linalg.lstsq(A, dst[:, 0], rcond=None); ay, *_ = np.linalg.lstsq(A, dst[:, 1], rcond=None)
for k, a, d in zip(P, A, dst): print('%-9s blad %4.0f px' % (k, np.hypot(a @ ax - d[0], a @ ay - d[1])))
print('ax', ax.round(3), 'ay', ay.round(3))
json.dump({'ax': ax.tolist(), 'ay': ay.tolist()}, open('aff.json', 'w'))
