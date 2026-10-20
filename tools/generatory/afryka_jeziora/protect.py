import os, re, json, csv
from common import *
prot = {}
def add(p, why):
    prot.setdefault(int(p), set()).add(why)
st = load_states()
for s, d in st.items():
    for p in d['vps']: add(p, 'vp')
    for p in d['pbuild']: add(p, 'bud_stanu')
# jednostki
for base in (MOD, GAME):
    dd = os.path.join(base, 'history', 'units')
    for f in os.listdir(dd):
        t = nocom(open(os.path.join(dd, f), 'rb').read().decode('utf-8-sig', 'ignore'))
        for p in re.findall(r'location\s*=\s*(\d+)', t): add(p, 'jednostka')
# adjacencies
for base in (MOD,):
    for row in open(os.path.join(base, 'map', 'adjacencies.csv'), encoding='latin-1'):
        a = row.split(';')
        if len(a) > 3 and a[0].strip().lstrip('-').isdigit():
            for k in (0, 1, 3):
                if a[k].strip().isdigit() and int(a[k]) > 0: add(a[k], 'adjacency')
for base in (MOD, GAME):
    f = os.path.join(base, 'map', 'adjacency_rules.txt')
    if os.path.exists(f):
        t = nocom(open(f, encoding='utf-8-sig', errors='ignore').read())
        for blk in re.findall(r'required_provinces\s*=\s*\{([^}]*)\}', t):
            for p in blk.split(): add(p, 'adj_rules')
        for p in re.findall(r'icon\s*=\s*(\d+)', t): add(p, 'adj_rules')
# skrypty moda i vanilli (common, events, history poza states)
pat = re.compile(r'(?:province|set_province_controller|target_province|location|capital_province|controls_province|province_id|spawn_province)\s*=\s*\{?\s*(\d+)')
patlist = re.compile(r'provinces\s*=\s*\{([\d\s]+)\}')
for base in (MOD, GAME):
    for sub in ('common', 'events', 'history/countries', 'history/general'):
        root = os.path.join(base, sub)
        if not os.path.isdir(root): continue
        for dp, dn, fn in os.walk(root):
            for f in fn:
                if not f.endswith('.txt'): continue
                t = nocom(open(os.path.join(dp, f), 'rb').read().decode('utf-8-sig', 'ignore'))
                for p in pat.findall(t): add(p, 'skrypt:' + sub)
                for blk in patlist.findall(t):
                    for p in blk.split(): add(p, 'skrypt:' + sub)
# history/states: set_province_controller w historii stanow (np. MJH)
for s, d in st.items():
    t = nocom(d['raw'].decode('utf-8-sig', 'ignore'))
    for p in re.findall(r'set_province_controller\s*=\s*(\d+)', t): add(p, 'kontroler')
json.dump({str(k): sorted(v) for k, v in prot.items()}, open('protected.json', 'w'))
print(len(prot))
