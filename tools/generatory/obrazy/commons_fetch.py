# szuka zdjęć na Wikimedia Commons i robi kontaktówki
# użycie: python -I commons_fetch.py queries.json out_dir [per_query]
import sys, os, json, re, time, io, urllib.request, urllib.parse
from PIL import Image, ImageDraw

UA = 'DejvORI-modding/0.1 (HOI4 mod event pictures; contact starykardora@gmail.com)'
API = 'https://commons.wikimedia.org/w/api.php'


def get(url, tries=3):
    # curl, bo certyfikaty Pythona są przeterminowane
    import subprocess
    for k in range(tries):
        r = subprocess.run(['curl', '-s', '-f', '-L', '-m', '40', '-A', UA, url], capture_output=True)
        if r.returncode == 0 and r.stdout:
            return r.stdout
        time.sleep(2 + 3 * k)
    raise RuntimeError('curl %s: %s' % (r.returncode, url[:100]))


def search(q, n):
    p = {'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': '6',
         'gsrsearch': q + ' filetype:bitmap', 'gsrlimit': str(n), 'prop': 'imageinfo',
         'iiprop': 'url|size|mime|extmetadata', 'iiurlwidth': '800'}
    d = json.loads(get(API + '?' + urllib.parse.urlencode(p)))
    pages = sorted(d.get('query', {}).get('pages', {}).values(), key=lambda x: x.get('index', 0))
    out = []
    for pg in pages:
        ii = (pg.get('imageinfo') or [{}])[0]
        if ii.get('mime') not in ('image/jpeg', 'image/png'):
            continue
        w, h = ii.get('width', 0), ii.get('height', 1)
        if w < 900 or w / h < 1.25:
            continue
        md = ii.get('extmetadata', {})
        val = lambda k: re.sub('<[^>]+>', '', md.get(k, {}).get('value', ''))[:120]
        out.append(dict(title=pg['title'], page=ii.get('descriptionurl'), thumb=ii.get('thumburl'),
                        license=val('LicenseShortName'), artist=val('Artist'), date=val('DateTimeOriginal'), q=q))
    return out


def main():
    qs = json.load(open(sys.argv[1], encoding='utf-8'))
    out = sys.argv[2]
    per = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    for ev, queries in qs.items():
        d = os.path.join(out, ev)
        if os.path.exists(os.path.join(d, 'meta.json')):
            continue
        os.makedirs(d, exist_ok=True)
        cands, seen = [], set()
        for q in queries:
            try:
                res = search(q, 40)
            except Exception as e:
                print('ERR', ev, q, e); continue
            k = 0
            for r in res:
                if r['title'] in seen or k >= per:
                    continue
                seen.add(r['title']); cands.append(r); k += 1
            time.sleep(0.5)
        ims = []
        for i, c in enumerate(cands):
            try:
                im = Image.open(io.BytesIO(get(c['thumb']))).convert('RGB')
            except Exception as e:
                print('ERR img', c['title'], e); continue
            c['n'] = len(ims) + 1
            im.save(os.path.join(d, '%02d.jpg' % c['n']), quality=90)
            ims.append((c, im))
            time.sleep(0.2)
        json.dump([c for c, _ in ims], open(os.path.join(d, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        sheet(ims, os.path.join(out, '_sheet_' + ev + '.jpg'))
        print(ev, len(ims))


def crop(im, W=397, H=153):
    # kadr jak w grze: 397x153, środek
    r = W / H
    w, h = im.size
    if w / h > r:
        nw = int(h * r); x = (w - nw) // 2; im = im.crop((x, 0, x + nw, h))
    else:
        nh = int(w / r); y = (h - nh) // 2; im = im.crop((0, y, w, y + nh))
    return im.resize((W, H), Image.LANCZOS)


def sheet(ims, path, cols=3):
    W, H = 397, 153
    rows = (len(ims) + cols - 1) // cols or 1
    s = Image.new('RGB', (cols * (W + 8), rows * (H + 22)), 'white')
    dr = ImageDraw.Draw(s)
    for k, (c, im) in enumerate(ims):
        x, y = (k % cols) * (W + 8), (k // cols) * (H + 22)
        s.paste(crop(im), (x + 4, y + 2))
        dr.rectangle((x + 4, y + H + 3, x + 40, y + H + 20), fill='black')
        dr.text((x + 8, y + H + 5), str(c['n']), fill='yellow')
        dr.text((x + 46, y + H + 5), c['title'][5:60], fill='black')
    s.save(path, quality=85)


if __name__ == '__main__':
    main()
