"""Kanal Katara: rzeka od morza (El Alamein, 1071) do jeziora 7148."""
import os, sys
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
P=os.path.join(sys.argv[1],'map','rivers.bmp')
im=Image.open(P); pal=im.getpalette(); r=np.array(im)
X=3255
assert (r[887:898,X]>=254).all() and (r[887:898,X-1]>=254).all() and (r[887:898,X+1]>=254).all()
r[888,X]=0
r[889:897,X]=7
o=Image.fromarray(r,'P'); o.putpalette(pal); tmp=P+'.tmp.bmp'; o.save(tmp)
d=open(tmp,'rb').read(); os.remove(tmp)
with open(P,'r+b') as f: f.write(d); f.truncate()
print('ok', len(d), os.path.getsize(P))
