import numpy as np, json
from common import *
z=np.load('plan.npz'); new=z['new']; I=z['I']
_,_,defs=load_map()
lake_ids=set(z['lake_ids'].tolist())
def land(p): return p in defs and defs[p][4]=='land' and p not in lake_ids
def graph(M):
    a=np.concatenate([M[:-1].ravel(),M[:,:-1].ravel()]); b=np.concatenate([M[1:].ravel(),M[:,1:].ravel()])
    k=a!=b; pairs=set(zip(a[k].tolist(),b[k].tolist()))
    g={}
    for x,y in pairs:
        if land(x) and land(y): g.setdefault(x,set()).add(y); g.setdefault(y,set()).add(x)
    return g
def comps(g, nodes):
    seen={}; c=0
    for n in nodes:
        if n in seen: continue
        st=[n]; seen[n]=c
        while st:
            x=st.pop()
            for y in g.get(x,()):
                if y not in seen: seen[y]=c; st.append(y)
        c+=1
    return seen
lake0=set()
g0=graph(I); g1=graph(new)
nodes=[p for p in np.unique(new) if land(p)]
c0=comps(g0,nodes); c1=comps(g1,nodes)
# prowincje, ktore przed byly razem, a teraz osobno
from collections import Counter
bad=[]
for p in nodes:
    for q in g0.get(p,()):
        if q in c1 and c1[p]!=c1[q]: bad.append((p,q))
grp={}
for p in nodes: grp.setdefault(c1[p],[]).append(p)
size={k:len(v) for k,v in grp.items()}
big=Counter({k:len(v) for k,v in grp.items()})
iso=[v for k,v in grp.items() if any(c1[p]!=c1[q] for p in v for q in g0.get(p,()) if q in c1)]
print('odciete grupy:', [sorted(v) for v in iso if len(v)<50])
nodes0=[p for p in np.unique(I) if land(p) or (p in defs and defs[p][4]=='land')]
def land0(p): return p in defs and defs[p][4]=='land'
def graph0(M):
    a=np.concatenate([M[:-1].ravel(),M[:,:-1].ravel()]); b=np.concatenate([M[1:].ravel(),M[:,1:].ravel()])
    k=a!=b; g={}
    for x,y in set(zip(a[k].tolist(),b[k].tolist())):
        if land0(x) and land0(y): g.setdefault(x,set()).add(y); g.setdefault(y,set()).add(x)
    return g
G0=graph0(I); C0=comps(G0,[p for p in np.unique(I) if land0(p)])
s0=Counter(C0.values()); s1=Counter(c1.values())
worse=[p for p in nodes if s1[c1[p]] < 0.5*s0[C0[p]]]
print('prowincje w mniejszej skladowej niz przed:', len(worse), sorted(worse)[:40])
