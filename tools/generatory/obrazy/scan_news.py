# skan news eventow bez wlasnego obrazka (vanilla albo brak), pomija te, co czekaja na wybor autora
# użycie: python -I scan_news.py <folder moda> "<obrazy od Ibuki>" news_rN.json
import re, glob, os, json, sys

MOD, IMG, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
own_tex = set(os.path.basename(p).lower() for p in glob.glob(MOD + '/gfx/event_pictures/*'))
spr = {}
for f in glob.glob(MOD + '/interface/*.gfx'):
    t = open(f, encoding='utf-8-sig', errors='ignore').read()
    for m in re.finditer(r'name\s*=\s*"?(GFX_[\w\-]+)"?[^{}]*?texture[fF]ile\s*=\s*"([^"]+)"', t):
        spr[m.group(1)] = m.group(2)
# obrazki autora
AUTHOR = ('hajnowka_fire', 'serbian_war', 'soviet_belarus')
loc = {}
for f in glob.glob(MOD + '/localisation/**/*.yml', recursive=True):
    for line in open(f, encoding='utf-8-sig', errors='ignore'):
        m = re.match(r'\s*([\w\.\-]+):\d*\s*"(.*)"\s*$', line)
        if m:
            loc[m.group(1)] = m.group(2)
pend = set(os.path.basename(d) for d in glob.glob(IMG + '/news_events/*/*') if glob.glob(d + '/propozycja_*'))
out = []
for f in sorted(glob.glob(MOD + '/events/*.txt')):
    t = open(f, encoding='utf-8-sig', errors='ignore').read()
    # tylko definicje (od kolumny 0), nie wywołania news_event = { id = X } w efektach
    for m in re.finditer(r'(?m)^news_event\s*=\s*\{', t):
        seg = t[m.end():m.end() + 2500]
        ev = re.search(r'\bid\s*=\s*([\w\.\-]+)', seg).group(1)
        p = re.search(r'\bpicture\s*=\s*(\S+)', seg[:1500])
        pic = p.group(1) if p else '(brak)'
        tex = spr.get(pic, '')
        own = ('_dv_' in pic or pic.startswith('GFX_country_event_random_') or any(a in pic for a in AUTHOR)
               or (tex and 'event_pictures' in tex and os.path.basename(tex).lower() in own_tex))
        if own:
            continue
        ti = re.search(r'\btitle\s*=\s*"?([\w\.\-]+)', seg)
        de = re.search(r'\bdesc\s*=\s*"?([\w\.\-]+)', seg)
        out.append(dict(id=ev, file=os.path.basename(f), title=loc.get(ti.group(1), ti.group(1)) if ti else '',
                        desc=loc.get(de.group(1), de.group(1)) if de else '', pic=pic,
                        stan='czeka' if ev in pend else 'nowy'))
for e in out:
    print(e['stan'], e['id'], e['pic'], '|', e['title'][:60])
json.dump([e for e in out if e['stan'] == 'nowy'], open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
