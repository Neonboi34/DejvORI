import numpy as np, json
from common import *
from nd import dilate
ids = np.load('ids0.npy'); W = 5632
defs = {}
for ln in open(os.path.join(MOD, 'map', 'definition.csv'), encoding='latin-1'):
    a = ln.strip().split(';')
    if len(a) >= 8 and a[0].isdigit(): defs[int(a[0])] = a
st = load_states(); p2s = {p: s for s, d in st.items() for p in d['prov']}
MU = np.load('MU_roll.npy')
Y0, Y1, X0, X1 = 700, 1850, 4950, 7250
R = np.concatenate([ids, ids], 1)[Y0:Y1, X0:X1]; M = MU[Y0:Y1, X0:X1]
Md = M.copy()
for _ in range(5): Md = dilate(Md)
u, c = np.unique(R[Md], return_counts=True)
land = [(int(p), int(k)) for p, k in zip(u, c) if defs[p][4] == 'land']
ss = {}
for p, k in land: ss.setdefault(p2s.get(p), []).append(p)
names = {}
import re
for base in (GAME, MOD):
    f = os.path.join(base, 'localisation', 'english', 'state_names_l_english.yml')
    for ln in open(f, encoding='utf-8-sig'):
        m = re.match(r'\s*STATE_(\d+):\d*\s*"([^"]*)"', ln)
        if m: names[int(m.group(1))] = m.group(2)
for s, ps in ss.items():
    allp = st[s]['prov'] if s else []
    inside = [p for p in allp if ((R == p) & M).any()]
    print(s, names.get(s), st[s]['owner'] if s else None, 'prow w strefie', len(ps), '/', len(allp), 'w masce', len(inside))
seas = [(int(p), int(k)) for p, k in zip(*np.unique(R[M], return_counts=True)) if defs[p][4] == 'sea']
tot = dict(zip(*np.unique(ids, return_counts=True)))
full = [p for p, k in seas if k >= 0.6 * tot[p] or tot[p] - k < 300]
print('morza w masce', len(seas), 'prawie cale', len(full))
json.dump({'states_near': [s for s in ss if s], 'seas': seas}, open('step1.json', 'w'))
