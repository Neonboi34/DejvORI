# Dopisuje do lista_eventow_Ibuki.txt (E:) czesc 2: wszystkie teksty Ibuki poza eventami
# Moje = klucze loc dodane lub zmienione po pierwszym commicie autora (3778cd6).
# Czesc 1 (eventy) zostaje bez zmian, czesc 2 jest podmieniana przy kazdym uruchomieniu.
# Uruchamiac: python -I gen_lista_tekstow.py
import subprocess, re, os, collections, datetime

MOD = r'C:\Users\MSI\Documents\Paradox Interactive\Hearts of Iron IV\mod\DejvORI'
OUT = r'E:\tymczasowe rzeczy RC mod\tłumaczenie z ibukowego\localisation\english\lista_eventow_Ibuki.txt'
MARK = '#' * 78 + '\nCZESC 2: POZOSTALE TEKSTY IBUKI (nie eventy)'
BASE = '3778cd6'
MAXLEN = 160

def git(*a):
    return subprocess.run(['git', '-C', MOD, *a], capture_output=True).stdout

rx = re.compile(r'^\s*([A-Za-z0-9_.\-]+):\d*\s*"(.*)"\s*$')

def loc(rev):
    d = {}
    for f in git('ls-tree', '-r', '--name-only', rev, 'localisation').decode().split('\n'):
        if not f.endswith('.yml'):
            continue
        for l in git('show', f'{rev}:{f}').decode('utf-8-sig', 'replace').splitlines():
            m = rx.match(l)
            if m:
                d[m.group(1)] = (f.replace('localisation/english/', ''), m.group(2))
    return d

# obiekty z kodu: id -> typ
def scan():
    obj = {}
    strip = lambda t: re.sub(r'#[^\n]*', '', t)
    def walk(folder):
        for root, _, fs in os.walk(os.path.join(MOD, folder)):
            for f in fs:
                if f.endswith('.txt'):
                    yield strip(open(os.path.join(root, f), encoding='utf-8-sig', errors='replace').read())
    def blocks(t, depth):
        d = 0; out = []
        for m in re.finditer(r'([A-Za-z0-9_.\-]+)\s*=\s*\{|\{|\}', t):
            if m.group(0).endswith('{'):
                if m.group(1) and d == depth:
                    out.append(m.group(1))
                d += 1
            else:
                d -= 1
        return out
    for t in walk('events'):
        for m in re.finditer(r'\bid\s*=\s*([A-Za-z0-9_]+\.\d+)', t):
            obj.setdefault(m.group(1), 'EVENT')
    for t in walk('common/national_focus'):
        for m in re.finditer(r'\bid\s*=\s*([A-Za-z0-9_]+)', t):
            obj.setdefault(m.group(1), 'FOKUS')
    for folder, depth, typ in [
            ('common/decisions/categories', 0, 'KATEGORIA DECYZJI'),
            ('common/decisions', 1, 'DECYZJA'),
            ('common/ideas', 2, 'IDEA'),
            ('common/dynamic_modifiers', 0, 'MODYFIKATOR'),
            ('common/country_leader', 1, 'CECHA'),
            ('common/characters', 1, 'POSTAC'),
            ('common/achievements', 0, 'ACHIEVEMENT'),
            ('common/bop', 0, 'BALANCE OF POWER'),
            ('common/game_rules', 0, 'REGULA GRY'),
            ('common/factions', 1, 'FRAKCJA')]:
        for t in walk(folder):
            for b in blocks(t, depth):
                obj.setdefault(b, typ)
    return obj

SUF = re.compile(r'(_desc|_DESC|\.desc|\.t|\.d|\.[a-z]|_tt|_title|_name|_long)$')

def classify(k, obj, file):
    base = k
    for _ in range(2):
        if base in obj:
            break
        m = SUF.search(base)
        if not m:
            break
        base = base[:m.start()]
    if base in obj:
        return obj[base], base
    m = re.match(r'^([A-Za-z0-9_]+\.\d+)\.', k)
    if m:
        return 'EVENT', m.group(1)
    if k.startswith('VICTORY_POINTS_'): return 'NAZWA MIASTA', k
    if k.startswith('STATE_'): return 'NAZWA STANU', k
    if k.endswith('_tt') or '_tt_' in k or 'tooltip' in k.lower(): return 'TOOLTIP', k
    if ('countries' in file or re.match(r'^[A-Z0-9]{3}(_[a-z]+)?(_DEF|_ADJ)?$', k)
            or re.match(r'^[A-Z0-9]{3}_[A-Za-z0-9_]*(_DEF|_ADJ|_communism|_fascism|_neutrality|_democratic)$', k)):
        return 'NAZWA KRAJU', re.sub(r'(_DEF|_ADJ)$', '', k)
    return 'INNE', k

def short(s):
    s = s.replace('\\n', ' / ')
    return s if len(s) <= MAXLEN else s[:MAXLEN - 3].rstrip() + '...'

ORDER = ['FOKUS', 'IDEA', 'DECYZJA', 'KATEGORIA DECYZJI', 'MODYFIKATOR', 'BALANCE OF POWER',
         'POSTAC', 'CECHA', 'ACHIEVEMENT', 'REGULA GRY', 'FRAKCJA', 'NAZWA KRAJU', 'NAZWA STANU',
         'NAZWA MIASTA', 'TOOLTIP', 'INNE']

def main():
    old, new = loc(BASE), loc('HEAD')
    obj = scan()
    groups = collections.defaultdict(dict)
    nowe = zm = 0
    for k, (f, txt) in new.items():
        if k in old and old[k][1] == txt:
            continue
        typ, base = classify(k, obj, f)
        if typ == 'EVENT':
            continue  # eventy sa w czesci 1
        st = 'nowy' if k not in old else 'zmieniony'
        nowe += st == 'nowy'; zm += st == 'zmieniony'
        groups[f].setdefault((typ, base), []).append((k, txt, st))
    stat = collections.Counter(t for g in groups.values() for (t, _) in g)
    out = [MARK, '#' * 78,
           f'Stan na {datetime.date.today()}, generator: ibuki modding\\generatory\\gen_lista_tekstow.py',
           'Fokusy, idee, decyzje, opisy, postacie, nazwy, tooltipy i reszta tekstow spoza eventow.',
           f'Tekst jest na liscie, jesli jego klucz doszedl albo sie zmienil po pierwszym commicie ({BASE}, 15.10.2026).',
           f'[zm] = poprawiony tekst, ktory byl juz w modzie. Dlugie teksty skrocone do {MAXLEN} znakow, \\n jako " / ".',
           '',
           f'Razem: {nowe} nowych kluczy + {zm} zmienionych, w {len(groups)} plikach.',
           'Obiekty: ' + ', '.join(f'{t} {n}' for t, n in sorted(stat.items(), key=lambda x: ORDER.index(x[0]))),
           '']
    for f in sorted(groups, key=lambda f: -sum(len(v) for v in groups[f].values())):
        g = groups[f]
        out += ['=' * 78, f'{f}  ({sum(len(v) for v in g.values())} kluczy)', '=' * 78]
        for typ in ORDER:
            objs = [(b, it) for (t, b), it in g.items() if t == typ]
            if not objs:
                continue
            out.append(f'--- {typ} ({len(objs)}) ---')
            for b, it in objs:
                if len(it) == 1 and it[0][0] == b:
                    k, txt, st = it[0]
                    out.append(f'  {b}{" [zm]" if st == "zmieniony" else ""}: "{short(txt)}"')
                    continue
                out.append(f'  {b}')
                for k, txt, st in it:
                    rest = (k[len(b):].lstrip('._') if k.startswith(b) else k) or '(nazwa)'
                    out.append(f'      {rest}{" [zm]" if st == "zmieniony" else ""}: "{short(txt)}"')
        out.append('')
    old_txt = open(OUT, encoding='utf-8-sig').read()
    head = old_txt.split(MARK)[0].rstrip('\n') + '\n\n\n'
    with open(OUT, 'w', encoding='utf-8-sig', newline='\r\n') as fo:
        fo.write(head + '\n'.join(out) + '\n')
    print(OUT, nowe, zm, dict(stat))

main()
