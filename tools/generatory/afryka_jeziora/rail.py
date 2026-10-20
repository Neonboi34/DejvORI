import os, json, numpy as np
from common import *
z = np.load('plan.npz'); I = z['I']; drown = set(int(v) for v in z['drown'])
new = np.load('final_new.npy')
changed = set(json.load(open('changed.json'))['changed'])
def pairs(M):
    A = np.concatenate([M[:-1].ravel(), M[:, :-1].ravel()]); B = np.concatenate([M[1:].ravel(), M[:, 1:].ravel()])
    k = A != B; s = set(zip(A[k].tolist(), B[k].tolist())); return s | {(b, a) for a, b in s}
lost = pairs(I) - pairs(new)
lost = {(a, b) for a, b in lost if a in changed and b in changed}
P = os.path.join(MOD, 'map', 'railways.txt')
raw = open(P, 'rb').read().decode('latin-1'); eol = '\r\n' if '\r\n' in raw else '\n'
out = []; cut = 0
for ln in raw.split(eol):
    a = ln.split()
    if len(a) < 3: out.append(ln); continue
    ps = [int(x) for x in a[2:]]
    if not any(p in drown for p in ps) and not any((x, y) in lost for x, y in zip(ps, ps[1:])):
        out.append(ln); continue
    segs, cur = [], []
    for q in ps:
        if q in drown:
            if len(cur) >= 2: segs.append(cur)
            cur = []
        elif cur and (cur[-1], q) in lost:
            if len(cur) >= 2: segs.append(cur)
            cur = [q]
        else: cur.append(q)
    if len(cur) >= 2: segs.append(cur)
    cut += 1; print(ln.strip(), '->', segs)
    for s in segs: out.append('%s %d %s ' % (a[0], len(s), ' '.join(map(str, s))))
open(P, 'wb').write(eol.join(out).encode('latin-1'))
print('przyciete', cut, 'utracone styki', len(lost) // 2)
