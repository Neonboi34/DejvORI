import os, re
from collections import Counter
from common import *
rdir = os.path.join(MOD, 'map', 'strategicregions')
st = load_states()
raw = {f: open(os.path.join(rdir, f), 'rb').read() for f in os.listdir(rdir)}
reg = {}
for f, b in raw.items():
    for q in re.search(r'provinces\s*=\s*\{([^}]*)\}', nocom(b.decode('utf-8-sig'))).group(1).split(): reg[int(q)] = f
move = {}
for s, d in st.items():
    if d['owner'] not in MU_TAGS: continue
    c = Counter(reg[p] for p in d['prov'])
    if len(c) > 1:
        tgt = c.most_common(1)[0][0]
        for p in d['prov']:
            if reg[p] != tgt: move[p] = tgt
print('przenosze', move)
for f, b in raw.items():
    t = b.decode('utf-8-sig'); m = re.search(r'provinces\s*=\s*\{([^}]*)\}', t); body = m.group(1)
    out = []
    for l in body.split('\n'):
        code, sep, com = l.partition('#')
        if not sep: l = re.sub(r'(?<!\S)(\d+)(?!\S)\s?', lambda mm: '' if int(mm.group(1)) in move and move[int(mm.group(1))] != f else mm.group(0), l)
        out.append(l)
    have = {int(x) for l in out for x in l.partition('#')[0].split()}
    add = [p for p, r in move.items() if r == f and p not in have]
    nb = ('\n\t\t' + ' '.join(map(str, add)) + ' ' if add else '') + '\n'.join(out)
    if nb != body:
        t = t[:m.start(1)] + nb + t[m.end(1):]
        open(os.path.join(rdir, f), 'wb').write((b'\xef\xbb\xbf' if b.startswith(b'\xef\xbb\xbf') else b'') + t.encode('utf-8'))
