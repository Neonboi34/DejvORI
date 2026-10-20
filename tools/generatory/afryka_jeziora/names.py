import json, re, os
from common import MOD
N = {0: 'Chott Melrhir Sea', 1: 'Lake Tritonis', 2: 'Lake Sirte', 3: 'Lake Tanezrouft', 4: 'Lake Fezzan',
     5: 'Lake El Djouf', 6: 'Lake Ptolemy', 7: 'Lake Mega-Chad', 8: 'Sudd Sea', 9: 'Congo Sea', 10: 'Lake Ntomba',
     11: 'Lake Makgadikgadi', 12: 'Lake Verneuk'}
g = json.load(open('groups.json'))
want = {int(p): N[int(c)] for c, ps in g.items() for p in ps}
p = os.path.join(MOD, 'localisation', 'english', 'victory_points_l_english.yml')
b = open(p, 'rb').read().decode('utf-8')
lines = b.split('\n'); rep = 0
for i, ln in enumerate(lines):
    m = re.match(r'\s*VICTORY_POINTS_(\d+):', ln)
    if m and int(m.group(1)) in want:
        lines[i] = ' VICTORY_POINTS_%s: "%s"' % (m.group(1), want.pop(int(m.group(1)))); rep += 1
b = '\n'.join(lines).rstrip('\n') + '\n' + ''.join(' VICTORY_POINTS_%d: "%s"\n' % (k, v) for k, v in sorted(want.items()))
open(p, 'wb').write(b.encode('utf-8'))
print('zamienione', rep, 'dodane', len(want))
