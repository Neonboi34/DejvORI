import numpy as np
from PIL import Image, ImageDraw
from nd import flood
Image.MAX_IMAGE_PIXELS=None
coef=np.load('coef.npy'); deg=int(open('deg.txt').read())
ox,oy=map(int,open('hoi_off.txt').read().split())
def feats(p):
    y, x = p[:, 0], p[:, 1]
    return np.stack([np.ones_like(x), x, y, x*x, x*y, y*y, x**3, y**3, x*x*y, x*y*y], 1)
blue=np.load('img_blue.npy')
# super-sampling: kazdy piksel obrazka na 4x4 podpunktow
ys,xs=np.nonzero(blue)
sub=np.array([(dy,dx) for dy in (-.375,-.125,.125,.375) for dx in (-.375,-.125,.125,.375)])
pts=(np.stack([ys,xs],1)[:,None,:]+sub[None]).reshape(-1,2)
P=feats(pts/700.0)[:,:deg]@coef
D=r"C:/Users/MSI/Documents/ibuki modding/DejvORI-dev/map/"
H,W=2048,5632
L=np.zeros((H,W),bool)
yy=np.round(P[:,0]).astype(int)+oy; xx=np.round(P[:,1]).astype(int)+ox
L[yy,xx]=True
# domkniecie dziurek 1px
from nd import dilate, erode
L=erode(dilate(L))
np.save('L_raw.npy',L)
print('px jezior', L.sum())
