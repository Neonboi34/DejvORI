import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
D=r"C:/Users/MSI/Documents/ibuki modding/DejvORI-dev/map/"
img=np.array(Image.open(D+'provinces.bmp').convert('RGB'))
H,W=img.shape[:2]
packed=(img[...,0].astype(np.int64)<<16)|(img[...,1].astype(np.int64)<<8)|img[...,2]
col=[];cont=[];typ=[]
lut={}
for ln in open(D+'definition.csv',encoding='latin-1'):
    a=ln.strip().split(';')
    if len(a)>=8 and a[0].isdigit():
        lut[(int(a[1])<<16)|(int(a[2])<<8)|int(a[3])]=(a[4],int(a[7]) if a[7].isdigit() else -1)
u,inv=np.unique(packed,return_inverse=True)
afr=np.array([lut[int(v)][0]!='sea' and lut[int(v)][1]==5 for v in u])[inv].reshape(packed.shape)
ys,xs=np.nonzero(afr); print('afr bbox',xs.min(),xs.max(),ys.min(),ys.max())
np.save('hoi_afr.npy',afr[ys.min():ys.max()+1,xs.min():xs.max()+1]); open('hoi_off.txt','w').write(f'{xs.min()} {ys.min()}')
Image.fromarray((afr[ys.min():ys.max()+1,xs.min():xs.max()+1]*255).astype(np.uint8)).save('hoi_afr.png')
