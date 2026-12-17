"""C206. Signed counts and necessary dimension, under a fixed extra monomial 036."""
from comptes import *
from functools import lru_cache
def targets(F,M,v):
    # Gather a strongest strict parity certificate per forbidden subset of axes.
    tab={}
    for i in np.flatnonzero(v>0):
        for m in M[i]:
            m=int(m)
            if m and (m not in tab or v[tab[m]]<v[i]):tab[m]=int(i)
    return tab
@lru_cache(None)
def first(masks,limit):
    # k axes survive these certificates iff no mask contains their entire k-subset.
    n=len(masks)
    hits=[sum(1<<j for j,m in enumerate(masks) if int(m)>>i&1) for i in range(64)]
    # Count by recursion. Ending early is exact when a prefix already escapes.
    @lru_cache(12000)
    def count(k,start,alive):
        if not alive:return math.comb(64-start,k)
        if not k:return 0
        if k==1:
            vals=0
            while alive:
                x=alive&-alive;vals|=masks[x.bit_length()-1];alive-=x
            return 64-start-(vals>>start).bit_count()
        return sum(count(k-1,i+1,alive&hits[i]) for i in range(start,65-k))
    for k in range(1,limit+1):
        m=count(k,0,(1<<n)-1)
        if not m:continue
        alive=(1<<n)-1;start=0;p=[]
        for j in range(k):
            for i in range(start,65-k+j):
                z=alive&hits[i]
                if count(k-j-1,i+1,z):
                    p.append(i);alive=z;start=i+1;break
        assert not alive and len(p)==k and all(any(not (int(t)>>i&1) for i in p) for t in masks)
        return k,m,tuple(p)
    return limit+1,None,None
def main():
    H=[];W=[];L=[];P=[]
    cubes0=cubes()
    Z=axes(cubes0[0]);F=faces(cubes0[0]);M=cover(Z,F)
    # Each column pair defines two different two-coordinate switches.
    for c in cubes0:
        totals={};scores=signed_levels(c.M,F)
        for q in range(16):
            tab=targets(F,M,scores[:,q])
            for m,k in tab.items():
                margin=int(scores[k,q])
                if m not in totals or margin>totals[m][0]:totals[m]=(margin,k,q)
            for size in (2,4,0):
                subset=tuple(sorted(m for m in tab if not size or m.bit_count()=={2:32,4:24}[size]))
                if not subset:k,count,p=1,64,(0,)
                else:k,count,p=first(subset,4)
                H.append(dict(model=c.key,q=q,support=size,masks=len(subset),lower=k,survivors=count,first=enc(p or [])))
            for m,k in sorted(tab.items()):
                if m.bit_count()!=32:continue
                u,v,gap=witness(Z,F,k,c.M[:,q])
                W.append(dict(model=c.key,q=q,mask=hex(m),face=k,gap=gap,scale=c.scale))
        for t in (32,0):
            masks=tuple(sorted(m for m in totals if not t or m.bit_count()==t))
            k,count,p=first(masks,5)
            L.append(dict(model=c.key,type='two' if t else 'all',masks=len(masks),lower=k,survivors=count,first=enc(p or [])))
            print(L[-1],flush=True)
        for m,(gap,k,q) in sorted(totals.items()):
            u,v,g=witness(Z,F,k,c.M[:,q]);assert g==gap
            P.append(dict(model=c.key,mask=hex(m),q=q,face=k,higher=enc(u),lower=enc(v),gap=gap,scale=c.scale))
    write('dimension',H);write('tailles',L);write('deplacements',W);write('collectifs',P)
if __name__=='__main__':main()
