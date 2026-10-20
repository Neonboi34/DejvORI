# flagi zastępcze dla tagów moda bez żadnej flagi (ani w modzie, ani w grze)
# użycie: python -I gen_placeholder_flags.py "<folder moda>"
# nie nadpisuje istniejących plików; prawdziwą flagę wystarczy wrzucić na miejsce zastępczej
import os, re, sys
from PIL import Image, ImageDraw

MOD = sys.argv[1]
GAME = r"C:/Program Files (x86)/Steam/steamapps/common/Hearts of Iron IV"
IDEOS = ['democratic', 'communism', 'fascism', 'neutrality']
SIZES = (('', (82, 52)), ('medium', (41, 26)), ('small', (10, 7)))


def has_flag(tag):
    for root in (MOD, GAME):
        d = os.path.join(root, 'gfx', 'flags')
        if os.path.isdir(d) and any(re.match(rf'{tag}(_|\.)', f) for f in os.listdir(d)):
            return True
    return False


def color_of(tag, file):
    # kolor z colors.txt moda, potem z common/countries/<plik>
    s = open(os.path.join(MOD, 'common', 'countries', 'colors.txt'), encoding='utf-8-sig', errors='ignore').read()
    m = re.search(rf'(?m)^{tag}\s*=\s*\{{[^}}]*?color\s*=\s*(?:rgb\s*)?\{{\s*(\d+)\s+(\d+)\s+(\d+)', s)
    if not m:
        for root in (MOD, GAME):
            p = os.path.join(root, 'common', file)
            if os.path.exists(p):
                m = re.search(r'color\s*=\s*(?:rgb\s*)?\{\s*(\d+)\s+(\d+)\s+(\d+)', open(p, encoding='utf-8-sig', errors='ignore').read())
                if m:
                    break
    return tuple(int(x) for x in m.groups()) if m else (120, 120, 120)


def draw(col):
    # pole w kolorze kraju, ciemniejszy pas na dole, biały pasek między nimi
    im = Image.new('RGBA', (82, 52), col + (255,))
    d = ImageDraw.Draw(im)
    dark = tuple(max(0, int(c * 0.55)) for c in col)
    d.rectangle([0, 34, 81, 51], fill=dark + (255,))
    d.rectangle([0, 31, 81, 33], fill=(240, 240, 240, 255))
    return im


# wszystkie pliki tagów (było tylko 00_countries.txt, przez co tagi Mu i Afryki nie dostawały flag)
_td = os.path.join(MOD, 'common', 'country_tags')
tags = [t for fn in sorted(os.listdir(_td)) if fn.endswith('.txt') and not fn.startswith('zz_dynamic')
        for t in re.findall(r'(?m)^([A-Z][A-Z0-9]{2})\s*=\s*"([^"]+)"', open(os.path.join(_td, fn), encoding='utf-8-sig').read())]
made = []
for tag, file in tags:
    if has_flag(tag):
        continue
    im = draw(color_of(tag, file))
    for sub, size in SIZES:
        x = im.resize(size, Image.LANCZOS)
        for suf in [''] + ['_' + i for i in IDEOS]:
            p = os.path.join(MOD, 'gfx', 'flags', sub, f'{tag}{suf}.tga')
            if os.path.exists(p):
                continue
            x.save(p)
            assert open(p, 'rb').read()[17] & 0x20 == 0, 'TGA origin top-left'
    made.append(tag)
print(len(made), 'flag zastepczych:', ' '.join(made))
