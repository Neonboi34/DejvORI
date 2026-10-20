import numpy as np
from PIL import Image
a=np.array(Image.open('src/lakes.png').convert('RGB')).astype(int)
print(a.shape, a[0,0], a[5,600], a[400,50])
R,G,B=a[...,0],a[...,1],a[...,2]
bg=(abs(R-a[0,0,0])<12)&(abs(G-a[0,0,1])<12)&(abs(B-a[0,0,2])<12)
blue=(B>180)&(R<80)&(G<120)
print('bg',bg.sum(),'blue',blue.sum())
np.save('img_land.npy',~bg); np.save('img_blue.npy',blue)
v=np.zeros(a.shape,np.uint8); v[~bg]=(150,150,150); v[blue]=(0,0,255)
Image.fromarray(v).save('img_mask.png')
