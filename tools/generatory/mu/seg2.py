import numpy as np
from PIL import Image
from nd import flood, dilate, erode
a = np.array(Image.open('src/book.png').convert('L')).astype(int)
gray = (a > 85) & (a < 180)
band = flood(gray, (260, 380))
print('pasmo', band.sum())
white = a > 185
inner = flood(white, (380, 420))
print('wnetrze', inner.sum(), 'z', a.size)
m = band | inner
# domkniecie: dylatacja 2 (linie konturu), wypelnienie dziur, erozja 1
for _ in range(2): m = dilate(m)
bg = flood(~m, (0, 0)); m = ~bg
for _ in range(1): m = erode(m)
np.save('book_mask.npy', m); np.save('book_band.npy', band)
v = np.stack([a] * 3, -1).astype(np.uint8)
v[m & ~band] = (v[m & ~band] * 0.5 + np.array([0, 160, 0]) * 0.5).astype(np.uint8)
v[band] = (v[band] * 0.5 + np.array([160, 80, 0]) * 0.5).astype(np.uint8)
Image.fromarray(v).save('book_seg.png'); print('mu px', m.sum())
