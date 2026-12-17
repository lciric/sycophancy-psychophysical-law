"""C209. Input graphs for the exact deletion calculation."""
from commun import *
from deux import banks
def init(b,source=None):
    B=list(banks())
    name,unit,T,R=B[b]
    ij=list(itertools.combinations(range(128),2))
    t=[(i,j) for i,j in ij if i^j==9 and i&9==1]
    h=[v for v in ij if v not in set(t)]
    panel=[(3,4,8),(0,11,13)][b] if source is None else source
    def make(M,P):
        return sorted((sum(d[k]**2 for k in panel),1<<i|1<<j) for d,(i,j) in zip(M,P))
    return make(T,t),make(R,h)
def bits(s):
    while s:
        k=s&-s
        yield k.bit_length()-1
        s-=k
ALL=(1<<128)-1
