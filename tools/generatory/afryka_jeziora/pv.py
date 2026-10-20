import numpy as np, json, sys
from PIL import Image, ImageDraw
from common import *
z=np.load('plan.npz'); new=z['new']; I=z['I']; X0,Y0=z['off']
_,_,defs=load_map()
lake_ids=set(z['lake_ids'].tolist())
prot={int(k) for k in json.load(open('protected.json'))}
typ=lambda p: defs[p][4] if p in defs else ('lake' if p in lake_ids else 'sea')
u,inv=np.unique(new,return_inverse=True); inv=inv.reshape(new.shape)
rng=np.random.default_rng(1)
cols=np.zeros((len(u),3),np.uint8)
for i,p in enumerate(u):
    t='lake' if p in lake_ids else typ(p)
    if t=='sea': cols[i]=(20,30,70)
    elif t=='lake': cols[i]=rng.integers(0,60,3)+(30,90,190)
    else: cols[i]=rng.integers(150,215,3) if p not in prot else (230,200,120)
v=cols[inv]
e=np.zeros(new.shape,bool); e[:-1]|=new[:-1]!=new[1:]; e[:,:-1]|=new[:,:-1]!=new[:,1:]
v[e]=(v[e]*0.6).astype(np.uint8)
x0,y0,x1,y1=[int(a) for a in sys.argv[1:5]]; S=int(sys.argv[5])
c=v[y0:y1,x0:x1]; Image.fromarray(np.kron(c,np.ones((S,S,1),np.uint8))).save(sys.argv[6])
