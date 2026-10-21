# Portrety obecnych przywódców świata (zdjęcia z infoboksów Wikipedii / Commons) dla państw bez portretu z moda
# użycie: python -I gen_world_leaders.py "<folder moda>"
# zdjęcia w cache (tools/generatory/obrazy/przywodcy), źródła i licencje w zrodla.txt obok
import os, re, sys, json, time, glob, subprocess, urllib.parse
from PIL import Image

MOD = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'obrazy', 'przywodcy')
OUT = 'gfx/leaders/DV_world'
UA = 'DejvORI-modding/0.1 (HOI4 mod leader portraits; contact starykardora@gmail.com)'
W, H = 156, 210

# istniejące postacie: tylko nowy portret (id postaci, plik, tytuł na en.wikipedii)
SWAP = {
    'USA_joe_biden': 'Joe Biden',
    'BRM_min_aung_hlaing': 'Min Aung Hlaing', 'NUG_duwa_lashi_la': 'Duwa Lashi La',
    'ARK_twan_mrat_naing': 'Twan Mrat Naing', 'NAL_n_ban_la': "N'Ban La", 'UWS_bao_youxiang': 'Bao Youxiang',
    'AFR_ALG_leader': 'Abdelmadjid Tebboune', 'AFR_ANG_leader': 'João Lourenço', 'AFR_BOT_leader': 'Duma Boko',
    'AFR_CAR_leader': 'Faustin-Archange Touadéra', 'AFR_CMR_leader': 'Paul Biya', 'AFR_COG_leader': 'Félix Tshisekedi',
    'AFR_DJI_leader': 'Ismaïl Omar Guelleh', 'AFR_EGY_leader': 'Abdel Fattah el-Sisi',
    'AFR_EQG_leader': 'Teodoro Obiang Nguema Mbasogo', 'AFR_ERI_leader': 'Isaias Afwerki',
    'AFR_GAB_leader': 'Brice Oligui Nguema', 'AFR_KEN_leader': 'William Ruto', 'AFR_LBA_leader': 'Abdul Hamid Dbeibeh',
    'AFR_MAD_leader': 'Michael Randrianirina', 'AFR_MLI_leader': 'Assimi Goïta', 'AFR_MLW_leader': 'Peter Mutharika',
    'AFR_MOR_leader': 'Mohammed VI of Morocco', 'AFR_MRT_leader': 'Mohamed Ould Ghazouani', 'AFR_MZB_leader': 'Daniel Chapo',
    'AFR_NGA_leader': 'Bola Tinubu', 'AFR_NMB_leader': 'Netumbo Nandi-Ndaitwah', 'AFR_RCG_leader': 'Denis Sassou Nguesso',
    'AFR_SUD_leader': 'Abdel Fattah al-Burhan', 'AFR_SUR_leader': 'Jennifer Geerlings-Simons', 'AFR_TUN_leader': 'Kais Saied',
    'AFR_ZAM_leader': 'Hakainde Hichilema', 'AFR_ZIM_leader': 'Emmerson Mnangagwa',
}
# nowi przywódcy: tag -> (imię w grze, pod-ideologia, tytuł na en.wikipedii)
NEW = {
    'AFG': ('Hibatullah Akhundzada', 'despotism', 'Hibatullah Akhundzada'),
    'AST': ('Anthony Albanese', 'socialism', 'Anthony Albanese'),
    'AUS': ('Friedrich Merz', 'conservatism', 'Friedrich Merz'),
    'BLR': ('Alexander Lukashenko', 'leninism', 'Alexander Lukashenko'),
    'CAN': ('Mark Carney', 'liberalism', 'Mark Carney'),
    'CUB': ('Miguel Diaz-Canel', 'conservatism', 'Miguel Díaz-Canel'),
    'CZE': ('Andrej Babis', 'conservatism', 'Andrej Babiš'),
    'DEN': ('Mette Frederiksen', 'socialism', 'Mette Frederiksen'),
    'ENG': ('Keir Starmer', 'socialism', 'Keir Starmer'),
    'FRA': ('Emmanuel Macron', 'liberalism', 'Emmanuel Macron'),
    'GRE': ('Kyriakos Mitsotakis', 'conservatism', 'Kyriakos Mitsotakis'),
    'HOL': ('Rob Jetten', 'liberalism', 'Rob Jetten'),
    'INS': ('Prabowo Subianto', 'despotism', 'Prabowo Subianto'),
    'ITA': ('Giorgia Meloni', 'conservatism', 'Giorgia Meloni'),
    'JAP': ('Sanae Takaichi', 'conservatism', 'Sanae Takaichi'),
    'LIT': ('Gitanas Nauseda', 'despotism', 'Gitanas Nausėda'),
    'MAL': ('Anwar Ibrahim', 'conservatism', 'Anwar Ibrahim'),
    'RAJ': ('Narendra Modi', 'conservatism', 'Narendra Modi'),
    'ROM': ('Nicusor Dan', 'conservatism', 'Nicușor Dan'),
    'SAU': ('Mohammed bin Salman', 'despotism', 'Mohammed bin Salman'),
    'SPR': ('Pedro Sanchez', 'socialism', 'Pedro Sánchez'),
    # 'UKR': ('Volodymyr Zelensky', 'leninism', 'Volodymyr Zelenskyy'),  # autor 2026-10-21: UKR prowadzi Zycio (gen_lore_portraits.py)
    'VEN': ('Delcy Rodriguez', 'marxism', 'Delcy Rodríguez'),
    'VIN': ('To Lam', 'leninism', 'Tô Lâm'),
    'YEM': ('Rashad al-Alimi', 'despotism', 'Rashad al-Alimi'),
    'YUG': ('Aleksandar Vucic', 'conservatism', 'Aleksandar Vučić'),
    'ARG': ('Javier Milei', 'liberalism', 'Javier Milei'),
    'BHU': ('Jigme Khesar Namgyel Wangchuck', 'despotism', 'Jigme Khesar Namgyel Wangchuck'),
    'CHL': ('Jose Antonio Kast', 'conservatism', 'José Antonio Kast'),
    'COL': ('Gustavo Petro', 'socialism', 'Gustavo Petro'),
    'DOM': ('Luis Abinader', 'conservatism', 'Luis Abinader'),
    'ECU': ('Daniel Noboa', 'conservatism', 'Daniel Noboa'),
    'ELS': ('Nayib Bukele', 'despotism', 'Nayib Bukele'),
    'EST': ('Kristen Michal', 'despotism', 'Kristen Michal'),
    'FIN': ('Alexander Stubb', 'conservatism', 'Alexander Stubb'),
    'HAI': ('Alix Didier Fils-Aime', 'conservatism', 'Alix Didier Fils-Aimé'),
    'HUN': ('Viktor Orban', 'conservatism', 'Viktor Orbán'),  # autor: na start Orban, Magyar w SPARE
    'IRQ': ('Mohammed Shia al-Sudani', 'conservatism', 'Mohammed Shia al-Sudani'),
    'JOR': ('Abdullah II', 'despotism', 'Abdullah II of Jordan'),
    'KUW': ('Mishal Al-Ahmad Al-Jaber Al-Sabah', 'despotism', 'Mishal Al-Ahmad Al-Jaber Al-Sabah'),
    'LAT': ('Evika Silina', 'despotism', 'Evika Siliņa'),
    'LEB': ('Joseph Aoun', 'conservatism', 'Joseph Aoun'),
    'MEX': ('Claudia Sheinbaum', 'socialism', 'Claudia Sheinbaum'),
    'MON': ('Ukhnaagiin Khurelsukh', 'socialism', 'Ukhnaagiin Khürelsükh'),
    'NEP': ('Sushila Karki', 'liberalism', 'Sushila Karki'),
    'NOR': ('Jonas Gahr Store', 'socialism', 'Jonas Gahr Støre'),
    'NZL': ('Christopher Luxon', 'conservatism', 'Christopher Luxon'),
    'OMA': ('Haitham bin Tariq', 'despotism', 'Haitham bin Tariq'),
    'PAL': ('Mahmoud Abbas', 'despotism', 'Mahmoud Abbas'),
    'PAR': ('Santiago Pena', 'conservatism', 'Santiago Peña'),
    'PER': ('Masoud Pezeshkian', 'despotism', 'Masoud Pezeshkian'),
    'PHI': ('Bongbong Marcos', 'conservatism', 'Bongbong Marcos'),
    'PRU': ('Jose Jeri', 'conservatism', 'José Jerí'),
    'SAF': ('Cyril Ramaphosa', 'socialism', 'Cyril Ramaphosa'),
    'SIA': ('Anutin Charnvirakul', 'conservatism', 'Anutin Charnvirakul'),
    'SWE': ('Ulf Kristersson', 'conservatism', 'Ulf Kristersson'),
    'SWI': ('Guy Parmelin', 'conservatism', 'Guy Parmelin'),
    'SYR': ('Ahmed al-Sharaa', 'despotism', 'Ahmed al-Sharaa'),
    'TUR': ('Recep Tayyip Erdogan', 'despotism', 'Recep Tayyip Erdoğan'),
    'URG': ('Yamandu Orsi', 'socialism', 'Yamandú Orsi'),
    'SLO': ('Robert Fico', 'socialism', 'Robert Fico'),  # istnieje przez blok 1939 w stanach z gry
    'MJH': ('Osama bin Laden', 'despotism', 'Osama bin Laden'),  # autor 2026-10-21; Shura z group chatu zostaje w historii
}
# postacie w plikach, ale bez miejsca w historii (do użycia w eventach)
SPARE = {'DV_HUN_magyar': ('Peter Magyar', 'conservatism', 'Péter Magyar')}
PARTY = {'conservatism': 'democratic', 'liberalism': 'democratic', 'socialism': 'democratic', 'despotism': 'neutrality',
         'leninism': 'communism', 'marxism': 'communism', 'fascism_ideology': 'fascism'}
# historia z gry stoi w 1936: kopia do moda + partia rządząca zgodna z przywódcą (ELS to też kopia z gry)
SETPOL = {'ELS'}
GAME = r"C:/Program Files (x86)/Steam/steamapps/common/Hearts of Iron IV"
EXISTING = {'USA': 'USA_joe_biden'}  # przywódca już jest postacią, tylko historia
# kadrowanie: (góra jako ułamek wysokości, zoom >1 = ciaśniej)
CROP = {'DV_AST_leader': (0.12, 1.8), 'DV_CHL_leader': (0.04, 2.4), 'NAL_n_ban_la': (0.08, 1.6), 'NUG_duwa_lashi_la': (0.27, 1.5),
        'UWS_bao_youxiang': (0.06, 1.5), 'CHI_gustaw_chiny': (0.0, 1.0)}
# zdjęcia spoza Wikipedii: id -> (plik w cache, źródło)
LOCAL = {'CHI_gustaw_chiny': ('CHI_gustaw_chiny.jpg', 'awatar kanalu YouTube Gustaw Chiny')}


def curl(url):
    for k in range(3):
        r = subprocess.run(['curl', '-s', '-f', '-L', '-m', '60', '-A', UA, url], capture_output=True)
        if r.returncode == 0 and r.stdout:
            return r.stdout
        time.sleep(2 + 3 * k)
    raise RuntimeError('curl %s: %s' % (r.returncode, url[:120]))


def wiki_image(title):
    q = urllib.parse.urlencode({'action': 'query', 'titles': title, 'prop': 'pageimages', 'piprop': 'original',
                                'format': 'json', 'redirects': 1})
    pages = json.loads(curl('https://en.wikipedia.org/w/api.php?' + q))['query']['pages']
    pg = next(iter(pages.values()))
    src = pg.get('original', {}).get('source', '').split('?')[0]
    if '/commons/' not in src:
        return None, None  # brak zdjęcia albo zdjęcie nie z Commons (fair use)
    fn = urllib.parse.unquote(src.rsplit('/', 1)[1])
    q = urllib.parse.urlencode({'action': 'query', 'titles': 'File:' + fn, 'prop': 'imageinfo',
                                'iiprop': 'extmetadata|url', 'iiurlwidth': 900, 'format': 'json'})
    ii = next(iter(json.loads(curl('https://commons.wikimedia.org/w/api.php?' + q))['query']['pages'].values()))['imageinfo'][0]
    md = ii.get('extmetadata', {})
    val = lambda k: re.sub('<[^>]+>', '', md.get(k, {}).get('value', '')).strip()[:150]
    return ii.get('thumburl') or ii['url'], '%s | %s | %s | %s' % (fn, val('LicenseShortName'), val('Artist'), ii['descriptionurl'])


def fetch(key, title):
    p = os.path.join(CACHE, key + '.jpg')
    if os.path.exists(p):
        return p
    url, info = wiki_image(title)
    if not url:
        print('BRAK ZDJECIA:', key, title)
        return None
    open(p, 'wb').write(curl(url))
    with open(os.path.join(CACHE, 'zrodla.txt'), 'a', encoding='utf-8') as f:
        f.write('%s: %s\n' % (key, info))
    return p


def portrait(key, src):
    im = Image.open(src).convert('RGB')
    w, h = im.size
    top, zoom = CROP.get(key, (0.03, 1.0))
    cw = w / zoom
    ch = cw * H / W
    if ch > h:
        ch = h
        cw = ch * W / H
    x0 = (w - cw) / 2
    y0 = min(max(0, top * h), h - ch)
    im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
    rel = '%s/%s.dds' % (OUT, key)
    im.save(os.path.join(MOD, rel), pixel_format='DXT1')
    im.save(os.path.join(CACHE, 'kadr', key + '.png'))
    return rel


def rw(fn, fix):
    raw = open(fn, encoding='utf-8', newline='').read()
    new = fix(raw)
    if new != raw:
        open(fn, 'w', encoding='utf-8', newline='').write(new)


def set_large(raw, cid, path):
    # podmienia large w portrets.civilian danej postaci
    m = re.search(r'(?m)^\t' + cid + r'\s*=\s*\{', raw)
    if not m:
        return raw
    i = raw.find('large', m.end())
    j = re.search(r'[\r\n]', raw[i:]).start() + i
    return raw[:i] + 'large = "%s"' % path + raw[j:]


os.makedirs(os.path.join(CACHE, 'kadr'), exist_ok=True)
os.makedirs(os.path.join(MOD, OUT), exist_ok=True)
paths = {}
for cid, title in SWAP.items():
    p = fetch(cid, title)
    if p:
        paths[cid] = portrait(cid, p)
for tag, (name, ide, title) in NEW.items():
    cid = 'DV_%s_leader' % tag
    p = fetch(cid, title)
    if p:
        paths[cid] = portrait(cid, p)
for cid, (name, ide, title) in SPARE.items():
    p = fetch(cid, title)
    if p:
        paths[cid] = portrait(cid, p)
for cid, (fn, _) in LOCAL.items():
    p = os.path.join(CACHE, fn)
    if os.path.exists(p):
        paths[cid] = portrait(cid, p)
    else:
        print('BRAK ZDJECIA:', cid, fn)

# podmiana portretów w istniejących postaciach (i w generatorze Bidena)
for fn in glob.glob(MOD + '/common/characters/*.txt'):
    def fix(raw):
        for cid, path in paths.items():
            if not cid.startswith('DV_'):
                raw = set_large(raw, cid, path)
        return raw
    rw(fn, fix)
if 'USA_joe_biden' in paths:
    rw(os.path.join(HERE, 'gen_world.py'), lambda raw: raw.replace('gfx/leaders/USA/Portrait_USA_Generic_1.dds', paths['USA_joe_biden']))

# nowe postacie
out = ['# wygenerowane przez gen_world_leaders.py (generatory), nie edytuj ręcznie', 'characters = {']
loc = ['l_english:']
for tag, (name, ide, title) in NEW.items():
    cid = 'DV_%s_leader' % tag
    if cid not in paths:
        continue
    out += ['\t%s = {' % cid, '\t\tname = %s' % cid, '\t\tportraits = {', '\t\t\tcivilian = {',
            '\t\t\t\tlarge = "%s"' % paths[cid], '\t\t\t}', '\t\t}', '\t\tcountry_leader = {',
            '\t\t\tideology = %s' % ide, '\t\t\texpire = "2150.1.1"', '\t\t}', '\t}']
    loc.append(' %s: "%s"' % (cid, name))
for cid, (name, ide, title) in SPARE.items():
    if cid not in paths:
        continue
    out += ['	%s = {' % cid, '		name = %s' % cid, '		portraits = {', '			civilian = {',
            '				large = "%s"' % paths[cid], '			}', '		}', '		country_leader = {',
            '			ideology = %s' % ide, '			expire = "2150.1.1"', '		}', '	}']
    loc.append(' %s: "%s"' % (cid, name))
out.append('}')
open(MOD + '/common/characters/DV_world_leaders.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
open(MOD + '/localisation/english/DV_world_leaders_l_english.yml', 'w', encoding='utf-8-sig', newline='\n').write('\n'.join(loc) + '\n')

# historia: blok 2026.1.1 na końcu (wykona się po starszych blokach z datą, np. 1939 w RAJ) i widać go w lobby
MARK = '# obecny przywodca (gen_world_leaders.py)'
BLK = re.compile(r'(?:\r?\n)*' + re.escape(MARK) + r'\r?\n2026\.1\.1 = \{.*?\r?\n\}\r?\n?', re.S)
leaders = {tag: 'DV_%s_leader' % tag for tag in NEW if 'DV_%s_leader' % tag in paths}
leaders.update(EXISTING)
for tag, cid in leaders.items():
    mine = glob.glob(MOD + '/history/countries/%s - *.txt' % tag)
    game = glob.glob(GAME + '/history/countries/%s - *.txt' % tag)
    if not mine:
        fn = os.path.join(MOD, 'history', 'countries', os.path.basename(game[0]))
        open(fn, 'wb').write(open(game[0], 'rb').read())
    else:
        fn = mine[0]
    raw = open(fn, encoding='utf-8', newline='').read()
    vanilla = bool(game) and BLK.sub('', raw).rstrip() == open(game[0], encoding='utf-8', newline='').read().rstrip()
    setpol = tag in NEW and (vanilla or tag in SETPOL)
    nl = '\r\n' if '\r\n' in raw else '\n'
    body = []
    if setpol:
        party = PARTY[NEW[tag][1]]
        pop = ' '.join('%s = %d' % (p, 55 if p == party else 15) for p in ('democratic', 'communism', 'fascism', 'neutrality'))
        body += ['\tset_politics = { ruling_party = %s }' % party, '\tset_popularities = { %s }' % pop]
    body += ['\trecruit_character = %s' % cid, '\tpromote_character = %s' % cid]
    blk = MARK + nl + '2026.1.1 = {' + nl + nl.join(body) + nl + '}' + nl
    rw(fn, lambda raw: BLK.sub('', raw).rstrip('\r\n') + nl + blk)

# dawniej on_startup dla krajów z historią z gry: nie było tego widać w lobby, teraz wszystko idzie przez historię
open(MOD + '/common/on_actions/DV_world_leaders_on_actions.txt', 'w', encoding='utf-8', newline='\n').write(
    '# wygenerowane przez gen_world_leaders.py (generatory), nie edytuj ręcznie\n'
    '# nieuzywane: przywodcy sa teraz w historii krajow (blok 2026.1.1), bo on_startup nie widac w lobby\n'
    'on_actions = {\n}\n')
print(len(paths), 'portretow')
