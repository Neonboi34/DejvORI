"""Mu: surowce stanow MUU wg terenu prowincji (gory -> stal/wolfram/chrom, dzungla -> kauczuk/aluminium, rowniny/bagna -> ropa).
python mu16_resources.py [apply]"""
import os, re, sys
import numpy as np
from common import *
M = lambda *p: os.path.join(MOD, *p)
APPLY = 'apply' in sys.argv
rng = np.random.default_rng(16)
img, ids, defs = load_map()
st = load_states()
mu_states = sorted(s for s, d in st.items() if d['owner'] in MU_TAGS)
size = dict(zip(*np.unique(ids, return_counts=True)))
# waga terenu na piksel
TW = {
    'mountain': dict(steel=2.0, tungsten=1.3, chromium=1.1, aluminium=0.3),
    'hills':    dict(steel=1.2, chromium=0.6, aluminium=0.5, tungsten=0.3),
    'jungle':   dict(rubber=2.2, aluminium=1.0, oil=0.3),
    'forest':   dict(rubber=0.5, steel=0.3, aluminium=0.3),
    'plains':   dict(oil=0.9, aluminium=0.4, steel=0.2),
    'marsh':    dict(oil=1.6, rubber=0.4),
    'desert':   dict(oil=1.8, chromium=0.4),
    'urban':    dict(),
}
TOTAL = dict(oil=110, steel=150, aluminium=80, rubber=90, tungsten=45, chromium=45)
SHARE = dict(oil=0.35, steel=0.5, aluminium=0.4, rubber=0.45, tungsten=0.25, chromium=0.3)  # czesc stanow z danym surowcem
res = {s: {} for s in mu_states}
for r, tot in TOTAL.items():
    sc = {}
    for s in mu_states:
        wsum = sum(size.get(p, 0) * TW.get(defs[p][6], {}).get(r, 0) for p in st[s]['prov'])
        sc[s] = wsum * rng.lognormal(0, 0.7)
    top = sorted(sc, key=lambda s: -sc[s])[:max(1, int(len(mu_states) * SHARE[r]))]
    tw = sum(sc[s] for s in top)
    for s in top:
        v = int(round(tot * sc[s] / tw))
        if v >= 2: res[s][r] = v
for s in mu_states:
    print(s, st[s]['file'][:26].ljust(26), ' '.join('%s=%d' % kv for kv in sorted(res[s].items())))
print('razem:', {r: sum(res[s].get(r, 0) for s in mu_states) for r in TOTAL})
if not APPLY: sys.exit()
for s in mu_states:
    d = st[s]; raw = d['raw']; t = raw.decode('utf-8-sig', 'ignore')
    eol = '\r\n' if '\r\n' in t else '\n'; t = t.replace('\r\n', '\n')
    t = re.sub(r'\n[ \t]*resources\s*=\s*\{[^}]*\}[ \t]*', '', t)
    if res[s]:
        blk = '\n\tresources={\n' + ''.join('\t\t%s=%d\n' % kv for kv in sorted(res[s].items())) + '\t}\n'
        t = re.sub(r'(\n[ \t]*state_category\s*=\s*\w+[^\n]*)', lambda m: m.group(1) + '\n' + blk, t, count=1)
        assert 'resources={' in t, s
    open(os.path.join(MOD, 'history', 'states', d['file']), 'wb').write((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'') + t.replace('\n', eol).encode('utf-8'))
print('zapisane')
