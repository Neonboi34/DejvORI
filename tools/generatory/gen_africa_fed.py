# Federacje na start: KEN East Africa, MLI Sahel, NGA West Africa, ELS Central America (ziemia członków, nazwy, kolory, flagi)
# użycie: python -I gen_africa_fed.py "<folder moda>"
# idempotentny; tagi członków zostają w grze bez ziemi, ich rdzenie zostają na stanach
import os, re, sys, glob
from PIL import Image, ImageDraw

MOD = sys.argv[1]
FED = {
    'KEN': ['UGA', 'TZN', 'RWA', 'BRD', 'SSD', 'SOM'],
    'MLI': ['VOL', 'NGR', 'CHA'],
    'NGA': ['DAH', 'TOG', 'GHA', 'IVO', 'LIB', 'SIE', 'GNA', 'GNB', 'GAM', 'SEN', 'CMR'],
    'ELS': ['GUA', 'HON', 'NIC', 'COS', 'PAN'],
}
EXTRA = {685: 'ELS'}  # Kanał Panamski (w grze USA)
GAME = r"C:/Program Files (x86)/Steam/steamapps/common/Hearts of Iron IV"
COLORS = {'KEN': (38, 122, 128), 'MLI': (196, 142, 58), 'NGA': (70, 150, 70), 'ELS': (40, 70, 160)}
NAMES = {
    'KEN': {
        'fascism': 'East African Dominion', 'democratic': 'East Africa Federation',
        'neutrality': 'East Africa Federation', 'communism': "East African People's Federation",
        '': 'East Africa Federation', 'ADJ': 'East African',
    },
    'MLI': {
        'fascism': 'Sahelian Imperium', 'democratic': 'Sahel Republic',
        'neutrality': 'Sahel Republic', 'communism': "Sahelian People's Republic",
        '': 'Sahel Republic', 'ADJ': 'Sahelian',
    },
    'NGA': {
        'fascism': 'West African Military Directorate', 'democratic': 'West African Federation',
        'neutrality': 'West African Federation', 'communism': "West African Socialist Federation",
        '': 'West African Federation', 'ADJ': 'West African',
    },
    'ELS': {
        'fascism': 'Central American Directorate', 'democratic': 'Federal Republic of Central America',
        'neutrality': 'Federal Republic of Central America', 'communism': "Central American People's Federation",
        '': 'Central America', 'ADJ': 'Central American',
    },
}
TITLES = {'KEN': 'East Africa Federation', 'MLI': 'Sahel Republic', 'NGA': 'West African Federation',
          'ELS': 'Federal Republic of Central America'}
IDEOS = ['democratic', 'communism', 'fascism', 'neutrality']
SIZES = (('', (82, 52)), ('medium', (41, 26)), ('small', (10, 7)))


def rw(fn, fix):
    raw = open(fn, encoding='utf-8', newline='').read()
    new = fix(raw)
    if new != raw:
        open(fn, 'w', encoding='utf-8', newline='').write(new)
        return 1
    return 0


def sid(fn):
    try:
        return int(os.path.basename(fn).split('-')[0].strip())
    except ValueError:
        return None


# stany z gry, których mod nie ma, a należą do członków: kopia do moda (ta sama nazwa pliku)
have = {sid(f) for f in glob.glob(MOD + '/history/states/*.txt')}
for fn in glob.glob(GAME + '/history/states/*.txt'):
    if sid(fn) in have:
        continue
    own = (re.search(r'owner\s*=\s*(\w+)', open(fn, encoding='utf-8', errors='ignore').read()) or [0, ''])[1]
    if sid(fn) in EXTRA or any(own in m or own == f for f, m in FED.items()):
        open(os.path.join(MOD, 'history', 'states', os.path.basename(fn)), 'wb').write(open(fn, 'rb').read())
# historia kraju z gry, jeśli mod jej nie ma
for tag in FED:
    if not glob.glob(MOD + f'/history/countries/{tag} - *.txt'):
        src = glob.glob(GAME + f'/history/countries/{tag} - *.txt')[0]
        open(os.path.join(MOD, 'history', 'countries', os.path.basename(src)), 'wb').write(open(src, 'rb').read())

# stany członków -> federacja, rdzeń federacji obok starego
moved = {}
for fn in glob.glob(MOD + '/history/states/*.txt'):
    t = open(fn, encoding='utf-8', errors='ignore').read()
    own = (re.search(r'owner\s*=\s*(\w+)', t) or [0, ''])[1]
    for fed, mem in FED.items():
        if EXTRA.get(sid(fn)) != fed and own not in mem and own != fed:
            continue
        def fix(raw, own=own, fed=fed):
            raw = re.sub(r'(owner\s*=\s*)' + own + r'\b', r'\g<1>' + fed, raw)
            raw = re.sub(r'(controller\s*=\s*)' + own + r'\b', r'\g<1>' + fed, raw)
            if not re.search(r'add_core_of\s*=\s*' + fed + r'\b', raw):
                nl = '\r\n' if '\r\n' in raw else '\n'
                raw = re.sub(r'(owner\s*=\s*' + fed + r'\b)', r'\1' + nl + '\t\tadd_core_of = ' + fed, raw, count=1)
            return raw
        if rw(fn, fix):
            moved.setdefault(fed, []).append(os.path.basename(fn))

# nazwy
locf = MOD + '/localisation/english/countries_l_english.yml'
def fix_loc(raw):
    for tag, nm in NAMES.items():
        for ide in IDEOS + ['']:
            key = f'{tag}_{ide}' if ide else tag
            name = nm[ide]
            raw = re.sub(rf'(?m)^( {key}:\d? ")[^"]*(")', lambda m: m[1] + name + m[2], raw)
            raw = re.sub(rf'(?m)^( {key}_DEF:\d? ")[^"]*(")', lambda m: m[1] + 'the ' + name + m[2], raw)
            raw = re.sub(rf'(?m)^( {key}_ADJ:\d? ")[^"]*(")', lambda m: m[1] + nm['ADJ'] + m[2], raw)
    return raw
rw(locf, fix_loc)

# kolory mapy
def fix_col(raw):
    for tag, (r, g, b) in COLORS.items():
        if not re.search(rf'(?m)^{tag}\s*=', raw):
            nl = '\r\n' if '\r\n' in raw else '\n'
            raw = raw.rstrip('\r\n') + nl + f'{tag} = {{{nl}\tcolor = rgb {{ 0 0 0 }}{nl}\tcolor_ui = rgb {{ 0 0 0 }}{nl}}}{nl}'
        raw = re.sub(rf'(?ms)^({tag}\s*=\s*\{{\s*color\s*=\s*rgb\s*\{{)[^}}]*(\}}\s*color_ui\s*=\s*rgb\s*\{{)[^}}]*(\}})',
                     rf'\g<1> {r} {g} {b} \g<2> {r} {g} {b} \g<3>', raw)
    return raw
rw(MOD + '/common/countries/colors.txt', fix_col)

# komentarz w historii kraju
for tag, title in TITLES.items():
    fn = glob.glob(MOD + f'/history/countries/{tag} - *.txt')[0]
    note = f'# {title} (gen_africa_fed.py): ' + ', '.join(FED[tag])
    rw(fn, lambda raw: raw if note in raw else re.sub(r'^(﻿?)', lambda m: m[1] + note + ('\r\n' if '\r\n' in raw else '\n'), raw, count=1))


# flagi (proste, rysowane kodem)
def flag_ken():
    im = Image.new('RGBA', (82, 52), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 81, 16], fill=(52, 130, 190, 255))   # jezioro Wiktorii
    d.rectangle([0, 17, 81, 34], fill=(20, 20, 20, 255))
    d.rectangle([0, 35, 81, 51], fill=(30, 130, 60, 255))
    d.rectangle([0, 15, 81, 18], fill=(245, 200, 40, 255))
    d.rectangle([0, 33, 81, 36], fill=(245, 200, 40, 255))
    d.ellipse([33, 18, 48, 33], fill=(245, 245, 245, 255), outline=(245, 200, 40, 255))
    return im


def flag_mli():
    im = Image.new('RGBA', (82, 52), (214, 170, 80, 255))  # piasek
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 81, 12], fill=(30, 110, 60, 255))
    d.rectangle([0, 39, 81, 51], fill=(160, 50, 30, 255))
    d.polygon([(0, 0), (28, 26), (0, 51)], fill=(25, 25, 25, 255))
    cx, cy, r = 9, 26, 6  # gwiazda
    import math
    pts = [(cx + (r if i % 2 == 0 else r * 0.4) * math.sin(i * math.pi / 5),
            cy - (r if i % 2 == 0 else r * 0.4) * math.cos(i * math.pi / 5)) for i in range(10)]
    d.polygon(pts, fill=(245, 200, 40, 255))
    return im


def flag_nga():
    im = Image.new('RGBA', (82, 52), (30, 120, 60, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 17, 81, 34], fill=(245, 245, 245, 255))
    d.rectangle([0, 35, 81, 51], fill=(200, 60, 40, 255))
    d.ellipse([31, 16, 50, 35], fill=(245, 200, 40, 255))
    d.ellipse([35, 20, 46, 31], fill=(30, 120, 60, 255))  # pierścień: członkowie razem
    return im


def flag_els():
    # niebieski-biały-niebieski jak dawna federacja, pięć... sześć wulkanów w trójkącie
    im = Image.new('RGBA', (82, 52), (0, 70, 160, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 17, 81, 34], fill=(245, 245, 245, 255))
    d.polygon([(33, 32), (41, 18), (49, 32)], fill=(245, 200, 40, 255))
    d.polygon([(35, 31), (41, 21), (47, 31)], fill=(40, 140, 70, 255))
    return im


for tag, im in (('KEN', flag_ken()), ('MLI', flag_mli()), ('NGA', flag_nga()), ('ELS', flag_els())):
    for sub, size in SIZES:
        x = im.resize(size, Image.LANCZOS)
        for suf in [''] + ['_' + i for i in IDEOS]:
            p = os.path.join(MOD, 'gfx', 'flags', sub, f'{tag}{suf}.tga')
            x.save(p)
            assert open(p, 'rb').read()[17] & 0x20 == 0, 'TGA origin top-left'

for fed, fs in moved.items():
    print(fed, len(fs), 'stanow:', ', '.join(sorted(fs)))
