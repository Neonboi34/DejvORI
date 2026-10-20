import numpy as np, re
from common import *
img, ids, defs = load_map(); np.save('ids0.npy', ids)
st = load_states(); p2s = {p: s for s, d in st.items() for p in d['prov']}
names = {}
for f in ('state_names_l_english.yml',):
    for base in (GAME, MOD):
        p = os.path.join(base, 'localisation', 'english', f)
        if os.path.exists(p):
            for ln in open(p, encoding='utf-8-sig'):
                m = re.match(r'\s*STATE_(\d+):\d*\s*"([^"]*)"', ln)
                if m: names[int(m.group(1))] = m.group(2)
H, W = ids.shape
xs = np.r_[4850:W, 0:1500]
sub = ids[850:1850][:, xs]
out = {}
for p in np.unique(sub):
    if p in defs and defs[p][4] == 'land':
        yy, xx = np.nonzero(sub == p)
        s = p2s.get(int(p))
        out.setdefault(s, []).append((int(p), len(yy), int(xx.mean()), int(yy.mean()) + 850))
for s, ps in sorted(out.items(), key=lambda t: (t[0] or 0)):
    if s is None: print('BEZ STANU', ps); continue
    n = sum(q[1] for q in ps)
    print(s, names.get(s, '?'), st[s]['owner'], 'prov', len(ps), 'px', n, 'x~', ps[0][2], 'y~', ps[0][3], st[s]['file'])
