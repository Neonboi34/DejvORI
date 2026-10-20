import numpy as np
from PIL import Image
from nd import flood, dilate, erode
a = np.array(Image.open('src/book.png').convert('L')).astype(int)
print(a.shape, np.percentile(a, [1, 5, 25, 50, 75, 95]))
# probki: szare pasmo ~ (280,250), biale wnetrze ~ (400,380), ocean (550,500)
for p in [(250, 300), (260, 380), (380, 420), (520, 550), (300, 230)]:
    print(p, a[p])
Image.fromarray(np.clip((a - 100) * 2, 0, 255).astype(np.uint8)).save('book_c.png')
