# Portrety, imiona i cechy przywódców od autora (Downloads\do moda, 2026-10-21) + generyczny portret "geografia"
# użycie: python -I gen_lore_portraits.py "<folder moda>" [folder z obrazkami]
# idempotentny; obrazki źródłowe kopiowane do tools/generatory/obrazy/lore_portrety
import os, re, sys, glob, shutil
from PIL import Image, ImageDraw

MOD = sys.argv[1]
SRC = sys.argv[2] if len(sys.argv) > 2 else r'C:/Users/MSI/Downloads/do moda'
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'obrazy', 'lore_portrety')
GAME = r"C:/Program Files (x86)/Steam/steamapps/common/Hearts of Iron IV"
OUT = 'gfx/leaders/DV_lore'
W, H = 156, 210

# kadr: ('cover', cx, cy, zoom) - środek kadru jako ułamek obrazka, zoom >1 = ciaśniej
#       ('fit', margines) - logo/flaga w całości na tle
# istniejące postacie: tag: (plik, id postaci, imię w grze albo None, kadr, cechy do dopisania)
OLD = {
    'BBL': ('bombel.png', 'BBL_bombel', 'Bombel', ('fit', 0.06), []),
    'DBL': ('Doblotyda.png', 'DBL_doblotyda', 'Doblotyda', ('cover', 0.5, 0.42, 1.0), []),
    'DNZ': ('fafik.png', 'DNZ_fafik', 'Fafik', ('cover', 0.36, 0.5, 1.0), ['DV_lodger']),
    'HRV': ('Harven.png', 'HRV_harven', 'Harven', ('cover', 0.42, 0.5, 1.0), ['DV_drama_server']),
    'SIL': ('antok.png', 'SIL_antok', 'Antok', ('cover', 0.5, 0.42, 1.25), ['DV_concrete']),
    'JPL': ('japlem.png', 'JPL_japlem', 'Japlem', ('cover', 0.5, 0.42, 1.0), []),
    'KAP': ('kapitan.png', 'KAP_kapitan', 'Kapitan', ('cover', 0.5, 0.5, 1.0), []),
    'CST': ('stone.png', 'CST_chester_stone', 'Chester Stone', ('cover', 0.5, 0.38, 1.0), []),
    'SOV': ('entropia.png', 'SOV_Entropia', 'Entropia', ('cover', 0.5, 0.5, 1.0), []),
    'RYP': ('astra.png', 'RYP_astra', 'Astra', ('cover', 0.32, 0.45, 1.0), []),
    'ORI_komi': ('komi.png', 'ORI_komi', 'Komi', ('cover', 0.5, 0.45, 1.0), []),
    'ORI_kulkien': ('kulkien.png', 'ORI_kulkien', 'Kulkien', ('fit', 0.04), []),
    'PIG': ('piggy.png', 'PIG_piggy', 'Piggy', ('fit', 0.05), ['DV_chonk']),
    'PLF': ('planeta.png', 'PLF_narrator', 'Planeta', ('fit', 0.04), ['DV_top_ten']),
    'MRK': ('marko.png', 'MRK_markon', 'Marko', ('cover', 0.5, 0.42, 1.0), []),
    'NRW': ('nerwowy.png', 'NRW_overthinker', 'Nerwowy', ('fit', 0.05), []),
    'CLW': ('klaunica.png', 'CLW_ringmaster', 'Klaunica', ('cover', 0.5, 0.42, 1.0), []),
    'SUC': ('suchar.png', 'SUC_suchar', 'Suchar', ('cover', 0.5, 0.45, 1.0), ['DV_ciompek']),
    'INM': ('Innemedium.png', 'INM_editor', 'Innemedium', ('fit', 0.04), ['DV_they_censor_us']),
}
# nowe postacie: tag: (plik, imię, pod-ideologia, kadr, cechy)
NEW = {
    'IRF': ('3strzaly.png', '3 Strzaly', 'marxism', ('cover', 0.5, 0.5, 1.0), ['DV_three_arrows']),
    'CHV': ('4chan.png', 'Anonymous', 'despotism', ('fit', 0.08), ['DV_anonymous']),
    'CAL': ('A._Schwarzenegger.png', 'Arnold Schwarzenegger', 'conservatism', ('cover', 0.5, 0.45, 1.0), ['DV_ill_be_back']),
    'ADT': ('alien.png', 'The Alien', 'despotism', ('cover', 0.37, 0.5, 1.0), ['DV_abductions']),
    'CAS': ('bigfoot.png', 'Bigfoot', 'liberalism', ('cover', 0.5, 0.38, 1.0), ['DV_out_of_focus']),
    'TFC': ('blueman.png', 'Blueman', 'despotism', ('cover', 0.66, 0.5, 1.0), []),
    'SAN': ('cj.png', 'Carl Johnson', 'conservatism', ('cover', 0.5, 0.42, 1.0), ['DV_here_we_go_again']),
    'VER': ('Flag_of_Vermont.png', 'Vermont State', 'liberalism', ('fit', 0.02), []),
    'FRG': ('forest.png', 'Forest', 'despotism', ('fit', 0.06), []),
    'ALM': ('succes.jpg', 'Success Guy', 'fascism_ideology', ('cover', 0.5, 0.5, 1.0), ['DV_success']),
    'HRD': ('hudson.png', 'Hudson', 'conservatism', ('fit', 0.04), []),
    'NWE': ('ibukiai.png', 'IbukiAI', 'liberalism', ('cover', 0.42, 0.45, 1.0), ['DV_ibuki_ai']),
    'DET': ('irobot.png', 'IRobot', 'despotism', ('cover', 0.5, 0.45, 1.0), ['DV_three_laws']),
    'FED': ('joeai.png', 'JoeAI', 'liberalism', ('cover', 0.62, 0.45, 1.0), ['USA_ai_or_not']),
    'KET': ('kant.png', 'Immanuel Kant', 'liberalism', ('cover', 0.5, 0.42, 1.0), ['DV_categorical_imperative']),
    'MID': ('kirk.png', 'Charlie Kirk', 'conservatism', ('cover', 0.5, 0.35, 1.0), ['DV_prove_me_wrong']),
    'NFR': ('napoloen.png', 'Napoleon Bonaparte', 'despotism', ('cover', 0.47, 0.24, 2.6), ['DV_grande_armee']),
    'CHG': ('Obama_portrait_crop.png', 'Barack Obama', 'socialism', ('cover', 0.5, 0.42, 1.0), ['DV_yes_we_can']),
    'TEX': ('patryktexas.png', 'Patryk Texas', 'conservatism', ('cover', 0.5, 0.2, 1.4), []),
    'NRU': ('Prigozin.png', 'Yevgeny Prigozhin', 'fascism_ideology', ('cover', 0.5, 0.4, 1.0), ['DV_march_on_moscow']),
    'FLO': ('santis.png', 'Ron DeSantis', 'conservatism', ('cover', 0.48, 0.3, 2.3), ['DV_florida_man']),
    'NEY': ('silwa.png', 'Curtis Sliwa', 'conservatism', ('cover', 0.5, 0.4, 1.0), ['DV_red_berets']),
    'CSA': ('siostrapulta.png', 'Siostrapulta', 'conservatism', ('fit', 0.08), []),
    'WEE': ('trump.png', 'Donald Trump', 'conservatism', ('cover', 0.52, 0.4, 1.35), ['DV_tariff_man']),
    'LEG': ('Vulpes.png', 'Vulpes Inculta', 'conservatism', ('cover', 0.5, 0.42, 1.0), ['DV_frumentarii']),
    'UKR': ('zycio.jpg', 'Zycio', 'leninism', ('cover', 0.5, 0.6, 1.5), []),
    'LUB': ('budda.png', 'Budda', 'despotism', ('cover', 0.5, 0.45, 1.0), []),
    'AZR': ('livv.png', 'Livv', 'liberalism', ('cover', 0.5, 0.42, 1.0), ['DV_glorp']),
}
PARTY = {'conservatism': 'democratic', 'liberalism': 'democratic', 'socialism': 'democratic', 'despotism': 'neutrality',
         'leninism': 'communism', 'marxism': 'communism', 'fascism_ideology': 'fascism'}
GENERIC = 'geografia.png'
# zmiany nazw krajów: klucz loc -> tekst
COUNTRY_NAMES = {'FRG': 'Forest', 'FRG_DEF': 'Forest', 'FRG_neutrality': 'Forest', 'FRG_neutrality_DEF': 'Forest',
                 'FRG_democratic': 'Forest', 'FRG_democratic_DEF': 'Forest', 'FRG_fascism': 'Forest', 'FRG_fascism_DEF': 'Forest',
                 'FRG_communism': 'Forest', 'FRG_communism_DEF': 'Forest',
                 'VER': 'Vermont State', 'VER_DEF': 'Vermont State', 'VER_neutrality': 'Vermont State',
                 'VER_neutrality_DEF': 'Vermont State', 'VER_democratic': 'Vermont State', 'VER_democratic_DEF': 'Vermont State'}

# cechy: id -> (modyfikatory, nazwa, opis)
TRAITS = {
    'DV_lodger': ({'stability_factor': 0.08}, 'Lights On Until Dawn',
                  'The most normal one in the group. Has a job, keeps every light in the house on and survives until morning.'),
    'DV_drama_server': ({'political_power_factor': 0.08, 'stability_factor': -0.05}, 'Harvenownia Admin',
                        'Ran the server with the most drama in history. Running a country is basically the same, just with more tanks.'),
    'DV_concrete': ({'production_speed_buildings_factor': 0.08}, 'Concrete Enthusiast',
                    'Loves concrete, Don\'t Starve and frogs, in that order. Mostly concrete.'),
    'DV_chonk': ({'army_morale_factor': 0.05}, 'Self-Aware Chonk',
                 'Jokes about his weight before anyone else can. Then goes back to Marvel Rivals.'),
    'DV_top_ten': ({'research_speed_factor': 0.05, 'stability_factor': -0.02}, 'Top 10 Facts You Did Not Know',
                   'Number 7 will shock you. Number 3 is a lie. Nobody fact-checks number 1.'),
    'DV_ciompek': ({'stability_factor': 0.03, 'political_power_factor': 0.03}, 'Ciompek',
                   'Has his own regional word for an idiot and uses it on world leaders. Favourite meme: spilling milk on a puppy.'),
    'DV_they_censor_us': ({'civilian_intel_factor': 0.15, 'drift_defence_factor': 0.15}, 'They Are Censoring Us',
                          'Every failure is proof the goblins got to the broadcast tower again.'),
    'DV_three_arrows': ({'army_defence_factor': 0.05, 'drift_defence_factor': 0.2}, 'Against Everyone at Once',
                        'Three arrows, three enemies. Nobody remembers which arrow is for whom.'),
    'DV_anonymous': ({'civilian_intel_factor': 0.2, 'stability_factor': -0.05}, 'We Are Legion',
                     'Nobody knows who leads the country. Every decree is signed with a frog.'),
    'DV_ill_be_back': ({'army_defence_factor': 0.05, 'war_support_factor': 0.05}, 'I\'ll Be Back',
                       'Already governed California once. Came back for the sequel.'),
    'DV_abductions': ({'research_speed_factor': 0.05}, 'Cattle Abductions',
                      'Research grants are funded by selling probed cows to Utah farmers.'),
    'DV_out_of_focus': ({'army_defence_factor': 0.05, 'civilian_intel_factor': 0.1}, 'Never in Focus',
                        'Every photo of the head of state is blurry. Intelligence agencies have given up.'),
    'DV_here_we_go_again': ({'army_morale_factor': 0.08, 'stability_factor': -0.03}, 'Ah Shit, Here We Go Again',
                            'Came back to Los Santos for one funeral and ended up running the state.'),
    'DV_success': ({'political_power_factor': 0.1}, 'Success Energy',
                   'Clenched fist, smug smile. Every policy works, at least in the meme.'),
    'DV_ibuki_ai': ({'research_speed_factor': 0.07, 'stability_factor': -0.03}, 'Writes Code at 3 AM',
                    'Governs New England through commits. Every law ships with a bug fix the next morning.'),
    'DV_three_laws': ({'production_factory_max_efficiency_factor': 0.05}, 'Three Laws, Optional',
                      'The factories run perfectly. Nobody asks what happened to the first law.'),
    'DV_categorical_imperative': ({'stability_factor': 0.08, 'war_support_factor': -0.05}, 'Categorical Imperative',
                                  'Only declares wars he could will to become universal law. So far, none.'),
    'DV_prove_me_wrong': ({'political_power_factor': 0.08, 'stability_factor': -0.03}, 'Prove Me Wrong',
                          'Sets up a folding table in every occupied city and waits for a debate.'),
    'DV_grande_armee': ({'army_attack_factor': 0.07, 'planning_speed': 0.1}, 'Grande Armee',
                        'Has a strong opinion about Russian winters and refuses to share it.'),
    'DV_yes_we_can': ({'stability_factor': 0.05, 'war_support_factor': 0.03}, 'Yes We Can',
                      'Chicago got the speech. Nobody is sure what exactly they can.'),
    'DV_march_on_moscow': ({'army_attack_factor': 0.08, 'stability_factor': -0.05}, 'Turned Around Before Moscow',
                           'Got 200 km from the capital once. The New Russian State is the second attempt.'),
    'DV_florida_man': ({'war_support_factor': 0.05, 'stability_factor': 0.02}, 'Florida Man in Chief',
                       'Every headline about the state starts with his job title.'),
    'DV_red_berets': ({'stability_factor': 0.05, 'army_defence_factor': 0.03}, 'Red Beret Patrols',
                      'The subway is safe. The red berets on the subway are a different question.'),
    'DV_tariff_man': ({'political_power_factor': 0.1, 'consumer_goods_factor': 0.03}, 'Tariff Man',
                      'Put tariffs on the weed from the other hangars. Prices doubled, approval too.'),
    'DV_frumentarii': ({'civilian_intel_factor': 0.2, 'army_intel_factor': 0.2}, 'Frumentarii',
                       'True to Caesar. The spies are everywhere, mostly in dog-head helmets.'),
    'DV_glorp': ({'stability_factor': -0.03, 'political_power_factor': 0.08}, 'Glorp',
                 'Answers every diplomatic note with "Tak!" or "Glorp". Both are legally binding.'),
}


def rw(fn, fix):
    raw = open(fn, encoding='utf-8', newline='').read()
    new = fix(raw)
    if new != raw:
        open(fn, 'w', encoding='utf-8', newline='').write(new)


def background():
    # ciemne tło jak przy portretach z gry: winieta od szarego do granatu
    im = Image.new('RGB', (W, H))
    px = im.load()
    for y in range(H):
        for x in range(W):
            d = ((x - W / 2) ** 2 / (W * 0.7) ** 2 + (y - H * 0.4) ** 2 / (H * 0.7) ** 2) ** 0.5
            t = min(1, d)
            px[x, y] = (int(78 - 50 * t), int(84 - 52 * t), int(96 - 54 * t))
    return im


BG = background()


def make(src, crop, key):
    im = Image.open(src).convert('RGBA')
    w, h = im.size
    if crop[0] == 'fit':
        m = crop[1]
        bw, bh = int(W * (1 - 2 * m)), int(H * (1 - 2 * m))
        s = min(bw / w, bh / h)
        # obrazek z pełnym tłem (białe logo): tło portretu w kolorze jego brzegu, bez kwadratu na ciemnym tle
        k = min(4, w // 10, h // 10)  # kilka pikseli od brzegu: część obrazków ma cienką ramkę
        edge = [im.getpixel((x, y)) for x in range(k, w - k, max(1, w // 20)) for y in (k, h - 1 - k)] + \
               [im.getpixel((x, y)) for y in range(k, h - k, max(1, h // 20)) for x in (k, w - 1 - k)]
        opaque = [p for p in edge if p[3] > 200]
        im = im.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)
        if len(opaque) > 0.8 * len(edge):
            col = tuple(sorted(opaque, key=lambda p: sum(p[:3]))[len(opaque) // 2][:3])
            out = Image.new('RGBA', (W, H), col + (255,))
        else:
            out = BG.copy().convert('RGBA')
        out.alpha_composite(im, ((W - im.width) // 2, (H - im.height) // 2))
    else:
        _, cx, cy, zoom = crop
        ch = h / zoom
        cw = ch * W / H
        if cw > w / zoom:
            cw = w / zoom
            ch = cw * H / W
        x0 = min(max(0, cx * w - cw / 2), w - cw)
        y0 = min(max(0, cy * h - ch / 2), h - ch)
        im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
        out = BG.copy().convert('RGBA')
        out.alpha_composite(im)
    out = out.convert('RGB')
    rel = '%s/%s.dds' % (OUT, key)
    out.convert('RGBA').save(os.path.join(MOD, rel))  # bez kompresji: 210 nie dzieli się przez 4, DXT1 mógł robić artefakty
    out.save(os.path.join(CACHE, 'kadr', key + '.png'))
    return rel


def block_span(raw, cid):
    m = re.search(r'(?m)^\t' + re.escape(cid) + r'\s*=\s*\{', raw)
    if not m:
        return None
    i, depth = m.end(), 1
    while depth:
        depth += {'{': 1, '}': -1}.get(raw[i], 0)
        i += 1
    return m.start(), i


def set_portrait(raw, cid, path):
    sp = block_span(raw, cid)
    if not sp:
        return raw
    a, b = sp
    blk = raw[a:b]
    nl = '\r\n' if '\r\n' in raw else '\n'
    if 'large' in blk:
        blk = re.sub(r'large\s*=\s*"?[^"\s}]+"?', 'large = "%s"' % path, blk, count=1)
    else:
        blk = re.sub(r'(name\s*=\s*\w+)', lambda m: m[1] + nl + '\t\tportraits = {' + nl + '\t\t\tcivilian = {' + nl +
                     '\t\t\t\tlarge = "%s"' % path + nl + '\t\t\t}' + nl + '\t\t}', blk, count=1)
    return raw[:a] + blk + raw[b:]


def add_traits(raw, cid, traits):
    sp = block_span(raw, cid)
    if not sp or not traits:
        return raw
    a, b = sp
    blk = raw[a:b]
    nl = '\r\n' if '\r\n' in raw else '\n'
    # sprzątanie po błędzie z 365bec6: cechy wpisane do bloku portraits (regex łapał "portraits = {")
    cl = blk.find('country_leader')
    if cl > 0:
        head = re.sub(r'(?m)^[ \t]*(?:%s)[ \t]*\r?\n' % '|'.join(TRAITS), '', blk[:cl])
        blk = head + blk[cl:]
    miss = [t for t in traits if not re.search(r'\b%s\b' % t, blk)]
    if not miss:
        return raw[:a] + blk + raw[b:]
    if re.search(r'(?<![\w])traits\s*=\s*\{', blk):
        blk = re.sub(r'((?<![\w])traits\s*=\s*\{)', lambda m: m[1] + ''.join(nl + '\t\t\t\t' + t for t in miss), blk, count=1)
    else:
        blk = re.sub(r'(ideology\s*=\s*\w+)', lambda m: m[1] + nl + '\t\t\ttraits = {' +
                     ''.join(nl + '\t\t\t\t' + t for t in miss) + nl + '\t\t\t}', blk, count=1)
    return raw[:a] + blk + raw[b:]


def patch_generator(cid, path, name):
    # generatory piszą te pliki od nowa, więc portret i imię trzeba też podmienić w ich źródle
    for py in glob.glob(HERE + '/*.py'):
        if py.endswith(('gen_lore_portraits.py', 'gen_world_leaders.py')):
            continue
        def fix(raw):
            if name:
                # tylko krotka (id, imie, portret) i loc.add(id, imie)
                q = re.escape(cid)
                raw = re.sub(r"('%s',\s*')[^']*(',\s*'gfx/)" % q, lambda m: m[1] + name + m[2], raw)
                raw = re.sub(r"(loc\.add\('%s',\s*')[^']*(')" % q, lambda m: m[1] + name + m[2], raw)
            i = raw.find("'%s'" % cid)
            if i < 0:
                i = raw.find('\t%s = {' % cid)
            if i < 0:
                return raw
            m = re.compile(r'gfx/leaders/[^"\']+\.dds').search(raw, i, i + 700)
            return raw[:m.start()] + path + raw[m.end():] if m else raw
        rw(py, fix)


LOCFILES = glob.glob(MOD + '/localisation/english/**/*.yml', recursive=True)


def set_loc(key, text):
    # podmiana w istniejącym pliku loc; True, jeśli klucz był
    found = False
    for lf in LOCFILES:
        if lf.endswith('DV_lore_leaders_l_english.yml'):
            continue
        raw = open(lf, encoding='utf-8-sig', newline='').read()
        if not re.search(r'(?m)^ %s:\d? "' % re.escape(key), raw):
            continue
        found = True
        rw(lf, lambda r: re.sub(r'(?m)^( %s:\d? ")[^"\r\n]*(")' % re.escape(key), lambda m: m[1] + text + m[2], r))
    return found


os.makedirs(os.path.join(CACHE, 'kadr'), exist_ok=True)
os.makedirs(os.path.join(MOD, OUT), exist_ok=True)
for f in glob.glob(SRC + '/*'):
    shutil.copy(f, CACHE)
src = lambda fn: os.path.join(CACHE, fn)

# istniejące postacie
locs = {}
chars_files = glob.glob(MOD + '/common/characters/*.txt')
for key, (fn, cid, name, crop, traits) in OLD.items():
    path = make(src(fn), crop, cid)
    for cf in chars_files:
        rw(cf, lambda raw: add_traits(set_portrait(raw, cid, path), cid, traits))
    patch_generator(cid, path, name)
    if name and not set_loc(cid, name):
        locs[cid] = name

# nowe postacie
out = ['# wygenerowane przez gen_lore_portraits.py (generatory), nie edytuj ręcznie', 'characters = {']
for tag, (fn, name, ide, crop, traits) in NEW.items():
    cid = 'DV_%s_lore_leader' % tag
    path = make(src(fn), crop, cid)
    out += ['\t%s = {' % cid, '\t\tname = %s' % cid, '\t\tportraits = {', '\t\t\tcivilian = {',
            '\t\t\t\tlarge = "%s"' % path, '\t\t\t}', '\t\t}', '\t\tcountry_leader = {', '\t\t\tideology = %s' % ide]
    if traits:
        out += ['\t\t\ttraits = {'] + ['\t\t\t\t' + t for t in traits] + ['\t\t\t}']
    out += ['\t\t\texpire = "2150.1.1"', '\t\t}', '\t}']
    locs[cid] = name
out.append('}')
open(MOD + '/common/characters/DV_lore_leaders.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')

# historia: blok 2026.1.1 na końcu (zastępuje też blok z gen_world_leaders.py, np. UKR)
MARK = '# przywodca od autora (gen_lore_portraits.py)'
BLKS = [re.compile(r'(?:\r?\n)*' + re.escape(mk) + r'\r?\n2026\.1\.1 = \{.*?\r?\n\}\r?\n?', re.S)
        for mk in (MARK, '# obecny przywodca (gen_world_leaders.py)')]
for tag, (fn, name, ide, crop, traits) in NEW.items():
    cid = 'DV_%s_lore_leader' % tag
    mine = glob.glob(MOD + '/history/countries/%s - *.txt' % tag)
    game = glob.glob(GAME + '/history/countries/%s - *.txt' % tag)
    if not mine:
        fn = os.path.join(MOD, 'history', 'countries', os.path.basename(game[0]))
        open(fn, 'wb').write(open(game[0], 'rb').read())
        copied = True
    else:
        fn = mine[0]
        raw = open(fn, encoding='utf-8', newline='').read()
        for b in BLKS:
            raw = b.sub('', raw)
        copied = bool(game) and raw.rstrip() == open(game[0], encoding='utf-8', newline='').read().rstrip()
    def fix(raw, cid=cid, ide=ide, copied=copied):
        for b in BLKS:
            raw = b.sub('', raw)
        nl = '\r\n' if '\r\n' in raw else '\n'
        body = []
        if copied:  # historia z gry stoi w 1936: partia zgodna z przywódcą
            party = PARTY[ide]
            pop = ' '.join('%s = %d' % (p, 55 if p == party else 15) for p in ('democratic', 'communism', 'fascism', 'neutrality'))
            body += ['\tset_politics = { ruling_party = %s }' % party, '\tset_popularities = { %s }' % pop]
        body += ['\trecruit_character = %s' % cid, '\tpromote_character = %s' % cid]
        return raw.rstrip('\r\n') + nl + MARK + nl + '2026.1.1 = {' + nl + nl.join(body) + nl + '}' + nl
    rw(fn, fix)

# cechy
tr = ['# wygenerowane przez gen_lore_portraits.py (generatory), nie edytuj ręcznie', 'leader_traits = {']
for t, (mods, name, desc) in TRAITS.items():
    tr += ['\t%s = {' % t, '\t\trandom = no'] + ['\t\t%s = %s' % (k, v) for k, v in mods.items()] + \
          ['\t\tai_will_do = { factor = 1 }', '\t}']
    locs[t] = name
    locs[t + '_desc'] = desc
tr.append('}')
open(MOD + '/common/country_leader/DV_lore_traits.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(tr) + '\n')

# generyczny portret: każdy przywódca bez portretu (losowi i postacie z portretem z gry)
gen = make(src(GENERIC), ('fit', 0.04), 'DV_generic_geografia')
open(MOD + '/interface/DV_lore_portraits.gfx', 'w', encoding='utf-8', newline='\n').write(
    'spriteTypes = {\n\tspriteType = {\n\t\tname = "GFX_portrait_dv_geografia"\n\t\ttexturefile = "%s"\n\t}\n}\n' % gen)
pf = os.path.join(MOD, 'portraits', '00_portraits.txt')
os.makedirs(os.path.dirname(pf), exist_ok=True)
van = open(GAME + '/portraits/00_portraits.txt', encoding='utf-8-sig').read().replace(chr(0xFEFF), '')  # w pliku z gry jest drugi BOM


def political_only(text):
    # w blokach political (i domyślnym male/female) wszystkie portrety -> geografia; generałowie i admirałowie bez zmian
    out, i = [], 0
    for m in re.finditer(r'political\s*=\s*\{', text):
        if m.start() < i:
            continue
        a, depth, j = m.end(), 1, m.end()
        while depth:
            depth += {'{': 1, '}': -1}.get(text[j], 0)
            j += 1
        out.append(text[i:a])
        out.append(re.sub(r'"GFX_[^"]+"', '"GFX_portrait_dv_geografia"', text[a:j]))
        i = j
    out.append(text[i:])
    return ''.join(out)


van = political_only(van)
van = van.replace('"GFX_portrait_unknown"', '"GFX_portrait_dv_geografia"').replace('"GFX_portrait_unknown_female"', '"GFX_portrait_dv_geografia"')
open(pf, 'w', encoding='utf-8', newline='\n').write(  # bez BOM: z BOM gra nie czyta pliku portretów (error.log 2026-10-21)
    '# kopia z gry (gen_lore_portraits.py): losowi przywodcy dostaja portret geografia\n' + van)
GENERIC_RE = re.compile(r'large\s*=\s*"?gfx/leaders/[^"\s]*(?:Generic|generic)[^"\s]*\.dds"?')
for cf in glob.glob(MOD + '/common/characters/*.txt'):
    def fix(raw):
        # tylko postacie z country_leader
        res, i = [], 0
        for m in re.finditer(r'(?m)^\t(\w+)\s*=\s*\{', raw):
            if m.start() < i:
                continue
            sp = block_span(raw, m[1])
            if not sp or sp[0] != m.start():
                continue
            a, b = sp
            blk = raw[a:b]
            if 'country_leader' in blk:
                blk = GENERIC_RE.sub('large = "%s"' % gen, blk)
            res.append(raw[i:a] + blk)
            i = b
        res.append(raw[i:])
        return ''.join(res)
    rw(cf, fix)

# nazwy postaci, cech i krajów
loc = ['l_english:'] + [' %s: "%s"' % (k, v.replace('"', "'")) for k, v in locs.items()]
open(MOD + '/localisation/english/DV_lore_leaders_l_english.yml', 'w', encoding='utf-8-sig', newline='\n').write('\n'.join(loc) + '\n')
rw(MOD + '/localisation/english/countries_l_english.yml', lambda raw: re.sub(
    r'(?m)^ (\w+):(\d?) "[^"]*"', lambda m: ' %s:%s "%s"' % (m[1], m[2], COUNTRY_NAMES[m[1]]) if m[1] in COUNTRY_NAMES else m[0], raw))
print(len(OLD), 'starych,', len(NEW), 'nowych,', len(TRAITS), 'cech')
