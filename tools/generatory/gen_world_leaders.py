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
    'MAL': ('Anwar Ibrahim', 'despotism', 'Anwar Ibrahim'),
    'RAJ': ('Narendra Modi', 'conservatism', 'Narendra Modi'),
    'ROM': ('Nicusor Dan', 'conservatism', 'Nicușor Dan'),
    'SAU': ('Mohammed bin Salman', 'despotism', 'Mohammed bin Salman'),
    'SPR': ('Pedro Sanchez', 'socialism', 'Pedro Sánchez'),
    'UKR': ('Volodymyr Zelensky', 'leninism', 'Volodymyr Zelenskyy'),
    'VEN': ('Delcy Rodriguez', 'fascism_ideology', 'Delcy Rodríguez'),
    'VIN': ('To Lam', 'conservatism', 'Tô Lâm'),
    'YEM': ('Rashad al-Alimi', 'despotism', 'Rashad al-Alimi'),
    'YUG': ('Aleksandar Vucic', 'conservatism', 'Aleksandar Vučić'),
}
# kraje z historią z gry (bez pliku w modzie): przywódca przez on_startup, jak Biden
STARTUP = {'AST', 'CAN', 'CUB', 'MAL', 'SAU', 'VEN', 'VIN', 'YEM'}
# kadrowanie: (góra jako ułamek wysokości, zoom >1 = ciaśniej)
CROP = {'DV_AST_leader': (0.12, 1.8), 'NAL_n_ban_la': (0.08, 1.6), 'NUG_duwa_lashi_la': (0.27, 1.5),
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
out.append('}')
open(MOD + '/common/characters/DV_world_leaders.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
open(MOD + '/localisation/english/DV_world_leaders_l_english.yml', 'w', encoding='utf-8-sig', newline='\n').write('\n'.join(loc) + '\n')

# historia (kraje z plikiem w modzie) albo on_startup (historia z gry)
eff = []
for tag in NEW:
    cid = 'DV_%s_leader' % tag
    if cid not in paths:
        continue
    if tag in STARTUP:
        eff.append('\t\t\t%s = { recruit_character = %s promote_character = %s }' % (tag, cid, cid))
        continue
    fn = glob.glob(MOD + '/history/countries/%s - *.txt' % tag)[0]
    def fix(raw, cid=cid):
        if 'recruit_character = ' + cid in raw:
            return raw
        nl = '\r\n' if '\r\n' in raw else '\n'
        # blok z datą startu na końcu: wykona się po starszych blokach z datą (np. 1939 w RAJ)
        blk = '# obecny przywodca (gen_world_leaders.py)%s2026.1.1 = {%s\trecruit_character = %s%s\tpromote_character = %s%s}%s' % (
            nl, nl, cid, nl, cid, nl, nl)
        return raw.rstrip('\r\n') + nl + blk
    rw(fn, fix)
open(MOD + '/common/on_actions/DV_world_leaders_on_actions.txt', 'w', encoding='utf-8', newline='\n').write(
    '# wygenerowane przez gen_world_leaders.py (generatory), nie edytuj ręcznie\n'
    '# obecni przywódcy krajów, których historia jest z gry\non_actions = {\n\ton_startup = {\n\t\teffect = {\n'
    + '\n'.join(eff) + '\n\t\t}\n\t}\n}\n')
print(len(paths), 'portretow')
