"""OOB z gry dla krajow bez historii w modzie: jednostki/floty/lotnictwo z Mu -> zastepcze miejsca."""
import os, re
from common import *
st = load_states()
mu_states = {s for s, d in st.items() if d['owner'] in MU_TAGS}
mu = {p for s in mu_states for p in st[s]['prov']}
mod_hist = {f.split(' ')[0] for f in os.listdir(os.path.join(MOD, 'history', 'countries'))}
FALL = {'USA': (1562, 378)}   # San Diego (prowincja z portem), Kalifornia (stan)
gd = os.path.join(GAME, 'history', 'units'); md = os.path.join(MOD, 'history', 'units')
for f in sorted(os.listdir(gd)):
    tag = f[:3]
    if tag in mod_hist or os.path.exists(os.path.join(md, f)): continue
    raw = open(os.path.join(gd, f), 'rb').read(); bom = raw.startswith(b'\xef\xbb\xbf')
    t = raw.decode('utf-8-sig', 'ignore'); t0 = t
    def rp(m):
        v = int(m.group(2))
        if v in mu:
            if tag not in FALL: raise SystemExit('brak zastepczego miejsca dla %s (%s)' % (tag, f))
            return '%s= %d # Mu: bylo %d' % (m.group(1), FALL[tag][0], v)
        return m.group(0)
    t = re.sub(r'((?:location|naval_base)\s*)=\s*(\d+)', rp, t)
    if 'air_wings' in t:
        def ra(m):
            v = int(m.group(2))
            if v in mu_states: return '%s%d = { # Mu: bylo %d' % (m.group(1), FALL[tag][1], v)
            return m.group(0)
        t = re.sub(r'(?m)^(\s*)(\d+)\s*=\s*\{', ra, t)
    if t != t0:
        open(os.path.join(md, f), 'wb').write((b'\xef\xbb\xbf' if bom else b'') + t.encode('utf-8'))
        print('poprawiony', f, t.count('# Mu: bylo'))
