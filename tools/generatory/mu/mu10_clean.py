import os, json, re
from common import *
M = lambda *p: os.path.join(MOD, 'map', *p)
j = json.load(open('mu10.json')); lost = set(j['lost'])
gone_states = set(j['old_states']) - {s['id'] for s in j['states']}
def filt(fn, sep, bad):
    raw = open(M(fn), 'rb').read().decode('latin-1'); e = '\r\n' if '\r\n' in raw else '\n'
    out = [l for l in raw.split(e) if not bad(l)]
    open(M(fn), 'wb').write(e.join(out).encode('latin-1')); return len(raw.split(e)) - len(out)
print('unitstacks', filt('unitstacks.txt', ';', lambda l: l.split(';')[0].isdigit() and int(l.split(';')[0]) in lost))
print('buildings', filt('buildings.txt', ';', lambda l: l.split(';')[0].isdigit() and int(l.split(';')[0]) in gone_states))
print('supply', filt('supply_nodes.txt', ' ', lambda l: len(l.split()) == 2 and int(l.split()[1]) in lost))
print('railways', filt('railways.txt', ' ', lambda l: len(l.split()) > 2 and any(int(x) in lost for x in l.split()[2:])))
st = load_states()
for s in gone_states: assert s not in st, s
print('usuniete stany', sorted(gone_states))
