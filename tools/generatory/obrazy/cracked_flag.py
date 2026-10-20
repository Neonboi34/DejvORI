# flaga ChRL (rysowana) + prawdziwe zdjęcie z Commons jako tekstura (mnożenie), jak pęknięta flaga USA w byl_020
# użycie: python -I cracked_flag.py tekstura.jpg wynik.jpg [multiply|overlay]
import sys, math
from PIL import Image, ImageDraw, ImageOps, ImageEnhance, ImageFilter, ImageChops

W, H = 1191, 794
U = W / 30
RED, YEL = (238, 28, 37), (255, 255, 0)


def star(d, cx, cy, r, rot):
    pts = []
    for i in range(10):
        a = rot + math.pi * i / 5
        rr = r if i % 2 == 0 else r * 0.382
        pts.append((cx + rr * math.sin(a), cy - rr * math.cos(a)))
    d.polygon(pts, fill=YEL)


def flag():
    im = Image.new('RGB', (W, H), RED)
    d = ImageDraw.Draw(im)
    star(d, 5 * U, 5 * U, 3 * U, 0)
    for x, y in [(10, 2), (12, 4), (12, 7), (10, 9)]:
        # małe gwiazdy wskazują środek dużej
        rot = math.atan2(5 - x, y - 5)
        star(d, x * U, y * U, U, rot)
    return im


def main():
    tex = Image.open(sys.argv[1]).convert('L')
    mode = sys.argv[3] if len(sys.argv) > 3 else 'multiply'
    f = flag()
    tex = ImageOps.fit(tex, f.size)
    tex = ImageOps.autocontrast(tex, cutoff=2)
    if mode == 'multiply':
        # jasne tło tekstury = czysta flaga, ciemne pęknięcia przyciemniają
        t = ImageEnhance.Brightness(tex).enhance(1.35).convert('RGB')
        out = ImageChops.multiply(f, t)
    else:
        # podwójna ekspozycja na zdjęciu
        base = Image.open(sys.argv[1]).convert('RGB')
        base = ImageOps.fit(base, f.size)
        out = Image.blend(base, f, 0.35)
    # winieta
    v = Image.new('L', f.size, 0)
    ImageDraw.Draw(v).ellipse((-W * 0.25, -H * 0.4, W * 1.25, H * 1.2), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(120))
    out = Image.composite(out, Image.new('RGB', f.size, (20, 10, 10)), v)
    # kadr z gwiazdami (proporcje eventu 397x153)
    ch = int(W * 153 / 397)
    out.crop((0, 0, W, ch)).save(sys.argv[2], quality=92)


if __name__ == '__main__':
    main()
