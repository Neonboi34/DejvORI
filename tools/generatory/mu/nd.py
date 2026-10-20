import numpy as np
from collections import deque
def flood(mask,seed):
    h,w=mask.shape; out=np.zeros_like(mask)
    if not mask[seed]: return out
    q=deque([seed]); out[seed]=True
    while q:
        y,x=q.popleft()
        for ny,nx in ((y+1,x),(y-1,x),(y,x+1),(y,x-1)):
            if 0<=ny<h and 0<=nx<w and mask[ny,nx] and not out[ny,nx]:
                out[ny,nx]=True; q.append((ny,nx))
    return out
def erode(m):
    e=m.copy(); e[1:]&=m[:-1]; e[:-1]&=m[1:]; e[:,1:]&=m[:,:-1]; e[:,:-1]&=m[:,1:]; return e
def dilate(m):
    e=m.copy(); e[1:]|=m[:-1]; e[:-1]|=m[1:]; e[:,1:]|=m[:,:-1]; e[:,:-1]|=m[:,1:]; return e
def opening(m,n):
    for _ in range(n): m=erode(m)
    for _ in range(n): m=dilate(m)
    return m
