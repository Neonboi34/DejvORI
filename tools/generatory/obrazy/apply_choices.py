# wybory autora: wybrane -> .dds w modzie, dodatkowe -> archiwum, reszta usunięta z folderu propozycji
# użycie: python -I apply_choices.py choices.json "<obrazy od Ibuki>" "<folder moda>"
import sys, os, json, glob, shutil, re
from PIL import Image

ch = json.load(open(sys.argv[1], encoding='utf-8'))
IMG = sys.argv[2]
MOD = sys.argv[3]
NE = os.path.join(IMG, 'news_events')
ARCH = os.path.join(IMG, 'archiwum')


def find(ev):
    for d in glob.glob(os.path.join(NE, '*', ev)):
        return d


def sources(d):
    t = open(os.path.join(d, 'zrodla.txt'), encoding='utf-8').read()
    head, _, rest = t.partition('\n\n')
    parts = {}
    for blk in re.split(r'\n(?=propozycja_\d+:)', rest.strip()):
        m = re.match(r'propozycja_(\d+):', blk)
        if m:
            parts[int(m.group(1))] = blk.strip()
    return head, parts


def copy_set(d, dst, nums, src, head, names=None):
    os.makedirs(dst, exist_ok=True)
    for n in nums:
        new = names(n) if names else 'propozycja_%d' % n
        for suf in ('.jpg', '_kadr.png'):
            shutil.copyfile(os.path.join(d, 'propozycja_%d%s' % (n, suf)), os.path.join(dst, new + suf))
    open(os.path.join(dst, 'zrodla.txt'), 'w', encoding='utf-8').write(head + '\n\n' + '\n\n'.join(src[n] for n in nums) + '\n')


sprites = []
tmp = os.path.join(IMG, '_tmp_wybor')
for ev, c in ch.items():
    d = find(ev)
    if c.get('pick') is None:
        continue
    head, src = sources(d)
    k = c['pick']
    group = os.path.basename(os.path.dirname(d))
    fn = 'news_event_dv_' + ev.lower().replace('.', '_') + '.dds'
    # .dds 397x153 DXT1 jak reszta obrazków moda
    Image.open(os.path.join(d, 'propozycja_%d_kadr.png' % k)).convert('RGB').save(
        os.path.join(MOD, 'gfx', 'event_pictures', fn), pixel_format='DXT1')
    sprites.append(('GFX_news_event_dv_' + ev.lower().replace('.', '_'), 'gfx/event_pictures/' + fn, ev))
    if c.get('archive'):
        copy_set(d, os.path.join(ARCH, group, ev), c['archive'], src, head)
    # najpierw kopia wybranego obok, potem czyszczenie folderu
    t = os.path.join(tmp, ev)
    copy_set(d, t, [k], src, head, names=lambda n: 'wybrane')
    shutil.rmtree(d)
    shutil.move(t, d)
shutil.rmtree(tmp, ignore_errors=True)
json.dump(sprites, open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), 'sprites.json'), 'w'), indent=0)
print(len(sprites), 'wybranych')
