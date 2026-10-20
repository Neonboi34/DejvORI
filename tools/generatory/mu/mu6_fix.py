import os, re, json
import numpy as np
from collections import defaultdict
from common import *
M = lambda *p: os.path.join(MOD, *p)
img, ids, defs = load_map(); H, W = ids.shape
j1 = json.load(open('mu1.json')); fs = set(j1['full_sea']); mus = set(j1['mu_ids'])
A = np.concatenate([ids[:-1].ravel(), ids[:, :-1].ravel()]); B = np.concatenate([ids[1:].ravel(), ids[:, 1:].ravel()])
k = A != B; adj = set(zip(A[k].tolist(), B[k].tolist())); adj |= {(b, a) for a, b in adj}
# 1. adjacencies przez zamienione morza
p = M('map', 'adjacencies.csv'); raw = open(p, 'rb').read().decode('latin-1'); eol = '\r\n' if '\r\n' in raw else '\n'
out = []
for row in raw.split(eol):
    a = row.split(';')
    if len(a) > 3 and a[0].isdigit() and a[3].strip().isdigit() and int(a[3]) in fs:
        f_, t_ = int(a[0]), int(a[1])
        print('usuwam' if (f_, t_) in adj else 'UWAGA brak styku', row)
        if (f_, t_) in adj: continue
    out.append(row)
open(p, 'wb').write(eol.join(out).encode('latin-1'))
# 2. naval_terrain w regionach bez morza
reg = {}
rdir = M('map', 'strategicregions')
for f in os.listdir(rdir):
    raw = open(os.path.join(rdir, f), 'rb').read(); t = raw.decode('utf-8-sig')
    ps = [int(x) for x in re.search(r'provinces\s*=\s*\{([^}]*)\}', nocom(t)).group(1).split()]
    if 'naval_terrain' in nocom(t) and not any(defs[q][4] == 'sea' for q in ps):
        t2 = re.sub(r'(?m)^(\s*)(naval_terrain\s*=\s*\w+)', r'\1# \2 # Mu: region bez morza', t)
        open(os.path.join(rdir, f), 'wb').write((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'') + t2.encode('utf-8'))
        print('naval_terrain zakomentowany w', f)
# 3. naval_base_spawn ze zlym morzem
st = load_states()
p = M('map', 'buildings.txt'); bl = open(p, 'rb').read().decode('latin-1').split('\r\n'); out = []
for ln in bl:
    a = ln.split(';')
    if len(a) == 7 and a[1] == 'naval_base_spawn' and a[0].isdigit() and any(q in mus for q in st[int(a[0])]['prov']):
        s = int(a[6]); gx, gy = int(round(float(a[2]))) % W, int(round(H - 1 - float(a[4])))
        if defs[s][4] != 'sea' or (int(ids[gy, gx]), s) not in adj:
            print('usuwam', ln); continue
    out.append(ln)
open(p, 'wb').write('\r\n'.join(out).encode('latin-1'))
# 4. prowincja 2513: spojnosc globalnie
from nd import flood
m = ids == 2513; y, x = np.argwhere(m)[0]
print('2513 spojna:', flood(m, (y, x)).sum() == m.sum(), m.sum())
