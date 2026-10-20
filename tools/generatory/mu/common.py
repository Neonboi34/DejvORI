import os, re, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
MOD=os.environ.get("VMOD", r"C:/Users/MSI/Documents/ibuki modding/DejvORI-dev")
GAME=r"C:/Program Files (x86)/Steam/steamapps/common/Hearts of Iron IV"
# właściciele stanów Mu (od 2026-10-21 Mu podzielone na państwa, gen_mu_split.py)
MU_TAGS={'MUU','PIG','SUC','INM','PLF','MRK','NRW','CLW'}
def nocom(t): return re.sub(r'#[^\n]*','',t)
def load_states():
    files={}
    for base in (GAME,MOD):
        d=os.path.join(base,'history','states')
        for f in os.listdir(d):
            m=re.match(r'\s*(\d+)',f)
            if m: files[int(m.group(1))]=(base,f)
    # mod nadpisuje po nazwie pliku; jesli inna nazwa a ten sam id - mod wygrywa (tak jak wyzej)
    st={}
    for sid,(base,f) in files.items():
        raw=open(os.path.join(base,'history','states',f),'rb').read()
        t=nocom(raw.decode('utf-8-sig','ignore'))
        m=re.search(r'provinces\s*=\s*\{([^}]*)\}',t)
        own=re.search(r'owner\s*=\s*(\w+)',t)
        vps=[int(a) for a in re.findall(r'victory_points\s*=\s*\{\s*(\d+)',t)]
        pb=[int(a) for a in re.findall(r'(?<![\w.])(\d{1,5})\s*=\s*\{',t[t.find('buildings'):] if 'buildings' in t else '')]
        st[sid]=dict(base=base,file=f,raw=raw,prov=[int(x) for x in m.group(1).split()] if m else [],owner=own.group(1) if own else None,vps=vps,pbuild=pb,impassable='impassable' in t)
    return st
def load_map():
    D=os.path.join(MOD,'map')
    img=np.array(Image.open(os.path.join(D,'provinces.bmp')).convert('RGB'))
    packed=(img[...,0].astype(np.int64)<<16)|(img[...,1].astype(np.int64)<<8)|img[...,2]
    defs={}; c2id={}
    for ln in open(os.path.join(D,'definition.csv'),encoding='latin-1'):
        a=ln.strip('\r\n').split(';')
        if len(a)>=8 and a[0].isdigit():
            defs[int(a[0])]=a; c2id[(int(a[1])<<16)|(int(a[2])<<8)|int(a[3])]=int(a[0])
    u,inv=np.unique(packed,return_inverse=True)
    ids=np.array([c2id.get(int(v),-1) for v in u])[inv].reshape(packed.shape)
    return img,ids,defs
