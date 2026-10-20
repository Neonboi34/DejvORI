"""Wycina pasy autostrad w Afganistanie jako nowe prowincje i stany SOV.
Uzycie: afg_roads.py MOD GAME OUT_DIR [apply]"""
import os, re, sys
from collections import deque
import numpy as np
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None

MOD, GAME, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
APPLY = len(sys.argv) > 4 and sys.argv[4] == 'apply'
M = lambda *p: os.path.join(MOD, *p)
AFG_STATES = [267, 415, 1005, 1006, 1007, 1008, 1009]
RADIUS = 4.2          # pol szerokosci pasa w pikselach
KABUL_DISK = 0.0      # 0 = bez wyjatku (Kabul i tak zostaje AFG przez VP)
MIN_PIECE = 12        # mniejsze kawalki pasa nie powstaja
MIN_REST = 25         # mniejsze resztki doklejane do pasa

# (lat, lon) miast
C = dict(
    hairatan=(37.23, 67.42), mazar=(36.71, 67.11), sheberghan=(36.67, 65.75), kholm=(36.69, 67.68),
    pulikhumri=(35.94, 68.71), baghlan=(36.13, 68.70), kunduz=(36.73, 68.86), sherkhan=(37.15, 68.60),
    taloqan=(36.74, 69.53), fayzabad=(37.12, 70.58), salang=(35.32, 69.03), charikar=(35.01, 69.17),
    kabul=(34.53, 69.17), sarobi=(34.59, 69.76), jalalabad=(34.43, 70.45), torkham=(34.12, 71.0),
    gardez=(33.60, 69.23), khost=(33.34, 69.92), maidanshar=(34.40, 68.87), ghazni=(33.55, 68.42),
    qalat=(32.11, 66.90), kandahar=(31.61, 65.71), girishk=(31.81, 64.57), lashkargah=(31.59, 64.37),
    delaram=(32.16, 63.43), zaranj=(30.96, 61.86), farah=(32.37, 62.11), shindand=(33.30, 62.14),
    herat=(34.35, 62.20), torghundi=(35.25, 62.27), islamqala=(34.66, 61.07), ghurian=(34.34, 61.47),
    chishti=(34.35, 63.73), chaghcharan=(34.52, 65.25), panjab=(34.38, 67.02), bamyan=(34.82, 67.83),
)
# grupy -> (id stanu, nazwa, lista polilinii)
GROUPS = [
    ('Salang Highway', [['hairatan', 'mazar', 'kholm', 'pulikhumri', 'salang', 'charikar', 'kabul'],
                        ['mazar', 'sheberghan']]),
    ('Kunduz Road', [['pulikhumri', 'baghlan', 'kunduz', 'sherkhan'], ['kunduz', 'taloqan', 'fayzabad']]),
    ('Jalalabad Road', [['kabul', 'sarobi', 'jalalabad', 'torkham'], ['kabul', 'gardez', 'khost']]),
    ('Kandahar Highway', [['kabul', 'maidanshar', 'ghazni', 'qalat', 'kandahar']]),
    ('Ring Road West', [['kandahar', 'girishk', 'delaram', 'farah', 'shindand', 'herat'],
                        ['girishk', 'lashkargah'], ['delaram', 'zaranj']]),
    ('Kushka Road', [['herat', 'torghundi'], ['herat', 'ghurian', 'islamqala']]),
    ('Central Route', [['herat', 'chishti', 'chaghcharan', 'panjab', 'maidanshar']]),
]

def read(p, enc='utf-8-sig'):
    return open(p, 'rb').read().decode(enc, 'ignore')

def state_file(sid):
    for base in (MOD, GAME):
        d = os.path.join(base, 'history', 'states')
        for f in os.listdir(d):
            if re.match(r'%d\s*-' % sid, f):
                return base, f
    raise SystemExit('brak stanu %d' % sid)

def nocomment(t):
    return re.sub(r'#[^\n]*', '', t)

states = {}
for sid in AFG_STATES:
    base, f = state_file(sid)
    raw = open(os.path.join(base, 'history', 'states', f), 'rb').read()
    t = nocomment(raw.decode('utf-8-sig'))
    prov = [int(x) for x in re.search(r'provinces\s*=\s*\{([^}]*)\}', t).group(1).split()]
    vps = {int(a) for a, _ in re.findall(r'victory_points\s*=\s*\{\s*(\d+)\s+([\d.]+)', t)}
    states[sid] = dict(base=base, file=f, raw=raw, prov=prov, vps=vps)
prov2state = {p: sid for sid, s in states.items() for p in s['prov']}

deflines = read(M('map', 'definition.csv'), 'latin-1').split('\n')
defs, col2id, used = {}, {}, set()
for ln in deflines:
    a = ln.strip('\r').split(';')
    if len(a) >= 8 and a[0].isdigit():
        pid = int(a[0]); c = (int(a[1]), int(a[2]), int(a[3]))
        defs[pid] = a; col2id[c] = pid; used.add(c)
max_id = max(defs)

img = np.array(Image.open(M('map', 'provinces.bmp')).convert('RGB'))
H, W = img.shape[:2]
packed = (img[..., 0].astype(np.int64) << 16) | (img[..., 1].astype(np.int64) << 8) | img[..., 2]
heights = np.array(Image.open(M('map', 'heightmap.bmp')))

# mapa id na wycinku wokol Afganistanu
mask_afg = np.zeros((H, W), bool)
for p in prov2state:
    c = [k for k, v in col2id.items() if v == p][0]
    mask_afg |= packed == ((c[0] << 16) | (c[1] << 8) | c[2])
ys, xs = np.nonzero(mask_afg)
Y0, Y1, X0, X1 = ys.min() - 3, ys.max() + 4, xs.min() - 3, xs.max() + 4
sub = packed[Y0:Y1, X0:X1]
lutp = {(r << 16) | (g << 8) | b: pid for (r, g, b), pid in col2id.items()}
ids = np.vectorize(lambda v: lutp.get(int(v), -1))(sub)
h, w = ids.shape

# unitstacks: pozycje typu 0 jako kotwice geo
us_lines = read(M('map', 'unitstacks.txt'), 'latin-1').split('\r\n')
pos0 = {}
for ln in us_lines:
    a = ln.split(';')
    if len(a) == 7 and a[1] == '0':
        pos0[int(a[0])] = (float(a[2]), H - 1 - float(a[4]))
# dopasowanie po skrajnych punktach granicy (pozycje w unitstacks to srodki prowincji, nie miasta)
LON0, LON1, LAT0, LAT1 = 60.50, 74.89, 38.49, 29.38
ay, ax = np.nonzero(mask_afg[Y0:Y1, X0:X1])
BX0, BX1, BY0, BY1 = ax.min(), ax.max(), ay.min(), ay.max()
def px(name):
    lat, lon = C[name]
    return BX0 + (lon - LON0) / (LON1 - LON0) * (BX1 - BX0), BY0 + (lat - LAT0) / (LAT1 - LAT0) * (BY1 - BY0)
anch = {}
for p, n in anch.items():
    print('kotwica %-10s blad %.1f px' % (n, np.hypot(*(np.array(px(n)) - (np.array(pos0[p]) - (X0, Y0))))))

# pasy
yy, xx = np.mgrid[0:h, 0:w]
def seg_dist(p, q):
    (x1, y1), (x2, y2) = p, q
    dx, dy = x2 - x1, y2 - y1
    t = np.clip(((xx - x1) * dx + (yy - y1) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
    return np.hypot(xx - (x1 + t * dx), yy - (y1 + t * dy))
afg = np.isin(ids, list(prov2state))
kx, ky = px('kabul')
kabul_disk = np.hypot(xx - kx, yy - ky) < KABUL_DISK
band = np.full((h, w), -1)
for g, (name, lines) in enumerate(GROUPS):
    d = np.full((h, w), 1e9)
    for line in lines:
        for a, b in zip(line, line[1:]):
            d = np.minimum(d, seg_dist(px(a), px(b)))
    band[(d <= RADIUS) & afg & ~kabul_disk & (band < 0)] = g

def components(mask):
    lab = np.zeros(mask.shape, int); n = 0
    for y0, x0 in zip(*np.nonzero(mask)):
        if lab[y0, x0]: continue
        n += 1; lab[y0, x0] = n; q = deque([(y0, x0)])
        while q:
            y, x = q.popleft()
            for ny, nx in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = n; q.append((ny, nx))
    return [np.argwhere(lab == i) for i in range(1, n + 1)]

new_ids = ids.copy()
pieces = []   # (nowe id, oryginal, grupa lub None)
nid = max_id
for p in sorted(prov2state):
    pm = ids == p
    for g in range(len(GROUPS)):
        for comp in components(pm & (band == g)):
            if len(comp) < MIN_PIECE:
                band[tuple(comp.T)] = -1
                continue
            nid += 1; new_ids[tuple(comp.T)] = nid; pieces.append((nid, p, g))
    rest = components(pm & (band < 0))
    if not rest:
        raise SystemExit('prowincja %d zjedzona w calosci' % p)
    # oryginalne id zostaje na kawalku z miastem albo najwiekszym
    cx, cy = np.array(pos0[p]) - (X0, Y0)
    keep = max(range(len(rest)), key=lambda i: (any((r == (int(round(cy)), int(round(cx)))).all() for r in rest[i]) if p in states[prov2state[p]]['vps'] else 0, len(rest[i])))
    for i, comp in enumerate(rest):
        if i == keep: continue
        if len(comp) < MIN_REST:
            # dokleja do sasiedniego kawalka pasa z tej prowincji
            nb = None
            for y, x in comp:
                for ny, nx in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
                    if 0 <= ny < h and 0 <= nx < w and ids[ny, nx] == p and new_ids[ny, nx] > max_id:
                        nb = new_ids[ny, nx]
            if nb is not None:
                new_ids[tuple(comp.T)] = nb; continue
        nid += 1; new_ids[tuple(comp.T)] = nid; pieces.append((nid, p, None))

# za male prowincje doklejane do sasiadow
MIN_PROV = 45
def nbrs(i):
    m = new_ids == i
    e = np.zeros_like(m)
    e[1:] |= m[:-1]; e[:-1] |= m[1:]; e[:, 1:] |= m[:, :-1]; e[:, :-1] |= m[:, 1:]
    e &= ~m
    v, c = np.unique(new_ids[e], return_counts=True)
    return dict(zip(v.tolist(), c.tolist()))
changed = True
while changed:
    changed = False
    for k, (n, o, g) in enumerate(pieces):
        if (new_ids == n).sum() >= MIN_PROV: continue
        nb = nbrs(n)
        gof = {pn: pg for pn, po, pg in pieces}
        if g is not None:
            cand = [x for x in nb if gof.get(x, -9) == g] or ([o] if o in nb else []) \
                or [x for x in nb if x in gof and gof[x] is not None]
        else:
            cand = [x for x in nb if (x in prov2state and prov2state[x] == prov2state[o]) or
                    (x in gof and gof[x] is None and prov2state[next(po for pn, po, pg in pieces if pn == x)] == prov2state[o])] \
                or [x for x in nb if x in gof]
        if not cand:
            print('nie da sie dokleic', n); continue
        tgt = max(cand, key=lambda x: nb[x])
        new_ids[new_ids == n] = tgt
        del pieces[k]; changed = True
        break
# numeracja bez dziur
ren = {n: max_id + 1 + i for i, (n, o, g) in enumerate(pieces)}
old = new_ids.copy()
for a, b in ren.items():
    new_ids[old == a] = b
pieces = [(ren[n], o, g) for n, o, g in pieces]
nid = max_id + len(pieces)

print('nowe prowincje:', max_id + 1, '-', nid, '(%d)' % (nid - max_id))
for g, (name, _) in enumerate(GROUPS):
    ps = [n for n, o, gg in pieces if gg == g]
    print('%-18s %2d prowincji' % (name, len(ps)))
print('resztki pociete:', [(n, o) for n, o, g in pieces if g is None])

# podglad
S = 5
prev = np.zeros((h, w, 3), np.uint8)
pal = [(220, 60, 60), (230, 120, 60), (200, 50, 140), (240, 80, 100), (180, 40, 40), (250, 150, 120), (160, 60, 90)]
for y in range(h):
    for x in range(w):
        i = new_ids[y, x]
        if i > max_id:
            g = next(gg for n, o, gg in pieces if n == i)
            prev[y, x] = pal[g] if g is not None else (120, 170, 120)
        elif afg[y, x]:
            prev[y, x] = (150, 190, 150)
        else:
            prev[y, x] = (90, 90, 90)
big = np.kron(prev, np.ones((S, S, 1), np.uint8))
edge = np.zeros((h * S, w * S), bool)
ni = np.kron(new_ids, np.ones((S, S), int))
edge[:-1] |= ni[:-1] != ni[1:]; edge[:, :-1] |= ni[:, :-1] != ni[:, 1:]
big[edge] = (0, 0, 0)
im = Image.fromarray(big); dr = ImageDraw.Draw(im)
for n in C:
    x, y = px(n); dr.ellipse((x*S-3, y*S-3, x*S+3, y*S+3), fill=(255, 255, 0)); dr.text((x*S+4, y*S-6), n, fill=(255, 255, 255))
im.save(os.path.join(OUT, 'afg_preview.png'))
if not APPLY:
    raise SystemExit('na sucho, nic nie zapisano')

# ---------- zapis ----------
FIRST_STATE = 1145
for f in os.listdir(M('history', 'states')) + os.listdir(os.path.join(GAME, 'history', 'states')):
    m = re.match(r'(\d+)', f)
    if m and int(m.group(1)) >= FIRST_STATE:
        raise SystemExit('stan %s juz istnieje' % f)
piece_of = {n: (o, g) for n, o, g in pieces}
new_state = {g: FIRST_STATE + g for g in range(len(GROUPS))}
def state_of(pid):
    if pid in piece_of:
        o, g = piece_of[pid]
        return prov2state[o] if g is None else new_state[g]
    return prov2state.get(pid)
all_prov = sorted(set(int(v) for v in np.unique(new_ids)) & (set(prov2state) | set(piece_of)))
cells = {pid: np.argwhere(new_ids == pid) for pid in all_prov}

_inner = {}
def interior(pid, k=0):
    # punkt gleboko w srodku prowincji (k-ty z kolei, zeby budynki sie nie nakladaly)
    if pid not in _inner:
        c = cells[pid]
        m = np.zeros((h + 2, w + 2), bool); m[c[:, 0] + 1, c[:, 1] + 1] = True
        last = m
        while True:
            e = np.zeros_like(m)
            e[1:-1, 1:-1] = m[1:-1, 1:-1] & m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:]
            if not e.any(): break
            last = m = e
        pts = np.argwhere(last) - 1
        pts = pts[np.argsort(((pts - c.mean(0)) ** 2).sum(1))]
        _inner[pid] = pts
    pts = _inner[pid]
    y, x = pts[k % len(pts)]
    return y, x

def world(y, x):
    gy, gx = Y0 + y, X0 + x
    return '%.2f;%.2f;%.2f' % (gx, heights[gy, gx] / 10.0, H - 1 - gy)

def prov_at(xs, zs):
    gx, gy = int(round(float(xs))), int(round(H - 1 - float(zs)))
    y, x = gy - Y0, gx - X0
    if 0 <= y < h and 0 <= x < w:
        return int(new_ids[y, x])
    return lutp.get(int(packed[gy, gx]), -1)

# 1. provinces.bmp + definition.csv
import random
random.seed(1979)
new_defs = []
for n, o, g in pieces:
    while True:
        c = (random.randint(16, 250), random.randint(16, 250), random.randint(16, 250))
        if c not in used: used.add(c); break
    for y, x in cells[n]:
        img[Y0 + y, X0 + x] = c
    d = defs[o]
    new_defs.append(';'.join([str(n), str(c[0]), str(c[1]), str(c[2])] + d[4:8]))
Image.fromarray(img, 'RGB').save(M('map', 'provinces.bmp'))
dtxt = read(M('map', 'definition.csv'), 'latin-1')
open(M('map', 'definition.csv'), 'w', encoding='latin-1', newline='').write(dtxt.rstrip('\n') + '\n' + '\n'.join(new_defs) + '\n')

# 2. unitstacks: pozycje poza wlasna prowincja do srodka, nowe prowincje dostaja kopie typow oryginalu
out, add = [], []
for ln in us_lines:
    a = ln.split(';')
    if len(a) == 7 and a[0].isdigit() and int(a[0]) in prov2state:
        p = int(a[0])
        if prov_at(a[2], a[4]) != p:
            a[2:5] = world(*interior(p, int(a[1]))).split(';')
        for n, o, g in pieces:
            if o == p:
                add.append(';'.join([str(n), a[1]] + world(*interior(n, int(a[1]))).split(';') + a[5:]))
        ln = ';'.join(a)
    out.append(ln)
if out[-1] == '':
    out = out[:-1] + add + ['']
else:
    out += add
open(M('map', 'unitstacks.txt'), 'wb').write('\r\n'.join(out).encode('latin-1'))

# 3. buildings
PP = ('bunker', 'supply_node', 'special_project_facility_spawn')
bl = read(M('map', 'buildings.txt'), 'latin-1').split('\r\n')
by_state = {}
for pid in all_prov:
    by_state.setdefault(state_of(pid), []).append(pid)
have = set()
keep_lines = []
templ = []
for ln in bl:
    a = ln.split(';')
    if len(a) == 7 and a[0].isdigit() and int(a[0]) in states:
        sid = int(a[0]); p = prov_at(a[2], a[4])
        if sid == 267 and a[1] not in PP:
            templ.append(a[1])
        if a[1] in PP:
            if state_of(p) != sid or (p, a[1]) in have:
                continue  # wygenerowane ponizej
            have.add((p, a[1]))
        elif state_of(p) != sid:
            big = max(by_state[sid], key=lambda q: len(cells[q]))
            a[2:5] = world(*interior(big, len(keep_lines))).split(';')
        ln = ';'.join(a)
    keep_lines.append(ln)
for sid, provs in sorted(by_state.items()):
    for p in provs:
        for i, t in enumerate(PP):
            if (p, t) not in have:
                keep_lines.append(';'.join([str(sid), t, world(*interior(p, i)), '0.00', '0']))
for g, sid in new_state.items():
    provs = sorted(by_state[sid], key=lambda q: -len(cells[q]))
    for i, t in enumerate(templ):
        p = provs[i % len(provs)]
        keep_lines.append(';'.join([str(sid), t, world(*interior(p, 3 + i)), '0.00', '0']))
open(M('map', 'buildings.txt'), 'wb').write('\r\n'.join(keep_lines).encode('latin-1'))

# 4. regiony strategiczne (pomija zakomentowane linie)
rdir = M('map', 'strategicregions')
rfiles = {f: open(os.path.join(rdir, f), 'rb').read() for f in os.listdir(rdir)}
for n, o, g in pieces:
    for f, raw in rfiles.items():
        t = raw.decode('utf-8-sig')
        m = re.search(r'provinces\s*=\s*\{', t)
        if not m: continue
        end = t.index('}', m.end())
        lines = t[m.end():end].split('\n'); hit = False
        for i, l in enumerate(lines):
            code, sep, com = l.partition('#')
            if re.search(r'(?<!\d)%d(?!\d)' % o, code):
                code = re.sub(r'(?<!\d)%d(?!\d)' % o, '%d %d' % (o, n), code, count=1)
                lines[i] = code + sep + com; hit = True; break
        if hit:
            t = t[:m.end()] + '\n'.join(lines) + t[end:]
            rfiles[f] = (b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'') + t.encode('utf-8')
            open(os.path.join(rdir, f), 'wb').write(rfiles[f])
            break
    else:
        raise SystemExit('brak regionu dla %d' % o)

# 5. stany
size = {p: int((ids == p).sum()) for p in prov2state}
for sid, s in states.items():
    t = s['raw'].decode('utf-8-sig')
    adds = [n for n, o, g in pieces if g is None and prov2state[o] == sid]
    m = re.search(r'provinces\s*=\s*\{([^}]*)\}', t)
    if adds:
        t = t[:m.start(1)] + m.group(1).rstrip() + ' ' + ' '.join(map(str, adds)) + ' ' + t[m.end(1):]
    tot = sum(size[p] for p in s['prov'])
    lost = sum(len(cells[n]) for n, o, g in pieces if g is not None and prov2state[o] == sid)
    mp = re.search(r'manpower\s*=\s*(\d+)', t)
    s['mp'] = int(mp.group(1)); s['tot'] = tot
    t = t[:mp.start(1)] + str(int(s['mp'] * (tot - lost) / tot)) + t[mp.end(1):]
    data = t.encode('utf-8')
    if s['raw'].startswith(b'\xef\xbb\xbf'): data = b'\xef\xbb\xbf' + data
    open(M('history', 'states', s['file']), 'wb').write(data)
for g, (name, _) in enumerate(GROUPS):
    sid = new_state[g]
    provs = sorted(by_state[sid])
    mp = sum(states[prov2state[piece_of[n][0]]]['mp'] * len(cells[n]) / states[prov2state[piece_of[n][0]]]['tot'] for n in provs)
    txt = ('state={\n\tid=%d\n\tname="STATE_%d" # %s\n\tmanpower = %d\n\tstate_category = pastoral\n\n'
           '\thistory={\n\t\towner = SOV\n\t\tadd_core_of = AFG\n\t\tbuildings = {\n\t\t\tinfrastructure = 3\n\t\t}\n\t}\n\n'
           '\tprovinces={\n\t\t%s \n\t}\n\tlocal_supplies=0.0\n}\n') % (sid, sid, name, mp, ' '.join(map(str, provs)))
    open(M('history', 'states', '%d-%s.txt' % (sid, name)), 'w', encoding='utf-8', newline='\n').write(txt)
    print('stan', sid, name, provs)

# 6. przejscia nieprzechodnie dla pocietych resztek
pairs = set()
for a, b in ((new_ids[:, :-1], new_ids[:, 1:]), (new_ids[:-1], new_ids[1:])):
    d = a != b
    pairs |= {(int(x), int(y)) for x, y in zip(a[d], b[d])}
pairs |= {(y, x) for x, y in pairs}
fam = lambda p: [p] + [n for n, o, g in pieces if o == p and g is None]
adj = read(M('map', 'adjacencies.csv'), 'latin-1').split('\n')
extra = []
for ln in adj:
    a = ln.split(';')
    if len(a) > 3 and a[2] == 'impassable' and a[0].lstrip('-').isdigit():
        x0, y0 = int(a[0]), int(a[1])
        for x in fam(x0):
            for y in fam(y0):
                if (x, y) != (x0, y0) and (x, y) in pairs:
                    extra.append(';'.join([str(x), str(y)] + a[2:]))
i = next(i for i, l in enumerate(adj) if l.startswith('-1;'))
adj[i:i] = extra
open(M('map', 'adjacencies.csv'), 'w', encoding='latin-1', newline='').write('\n'.join(adj))
print('nowe impassable:', extra)

# 7. lokalizacja
lp = M('localisation', 'english', 'state_names_l_english.yml')
raw = open(lp, 'rb').read().decode('utf-8-sig')
nl = '\r\n' if '\r\n' in raw else '\n'
key = ' STATE_1144: "Springfield"' + nl
assert key in raw
loc = ''.join(' STATE_%d: "%s"%s' % (new_state[g], name, nl) for g, (name, _) in enumerate(GROUPS))
open(lp, 'wb').write(b'\xef\xbb\xbf' + raw.replace(key, key + loc, 1).encode('utf-8'))
print('gotowe')
