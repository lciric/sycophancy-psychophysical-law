"""C213. Numerical branch search on the dual unit ball. Certificate generated separately."""
from inverse213 import *
from base212 import banks
from functools import lru_cache
def rows():
    H=directions()
    L=max(F(x).denominator for b in banks()[:2] for v in b['A'] for x in v)
    g=[int(i&37).bit_count()%2 for i in range(128)]
    B=H[np.arange(32),[2*g[i]+g[i^9] for i in weak]]
    T=np.array([np.subtract(banks()[g[i]]['A'][i],banks()[g[i^9]]['A'][i^9]) for i in weak])
    assert np.array_equal(T*L,B)
    return B,L
def oracle(B):
    U,L,V=np.linalg.svd(B,full_matrices=False)
    P=V.T/L
    def support(w):
        a=P.T@w;z=linprog(-a/np.linalg.norm(a),A_ub=U,b_ub=np.ones(32),bounds=(None,None),method='highs-ds')
        assert z.success
        v=P@z.x
        ix=np.flatnonzero(z.ineqlin.marginals<-1e-8)
        return w@v,v,ix
    return support
def choose(B):
    n=B.shape[1];sup=oracle(B)
    axes=[[sup(k*e) for k in (-1,1)] for e in np.eye(n)]
    best=(0.,None,None)
    for r in axes:
        for h,v,q in r:
            for t in range(20):
                s=np.where(v>0,1,-1)
                h,v,q=sup(s)
                if h>best[0]:best=h,v,q
                if np.all(v*s>=0):break
    print('start',best[0],best[2],flush=True)
    return axes,best
def search(limit):
    B,L=rows();oracle0=oracle(B)
    axes,best=choose(B)
    print('axis',1/(2*L*max(x[0] for r in axes for x in r)),flush=True)
    # Bound using a secant for abs over each unknown coordinate.
    lo,hi=np.array([[-r[0][0],r[1][0]] for r in axes]).T
    a=(hi+lo)/(hi-lo);b=-2*hi*lo/(hi-lo)
    n=0;closed=0;maxd=0
    def test(active,signs):
        nonlocal n,closed,best,maxd
        mask=signs==0;d=sum(~mask)
        h,v,Q=oracle0(np.where(mask,a,signs));n+=1
        if sum(abs(v))>best[0]+1e-12:best=(sum(abs(v)),v,Q)
        ub=h+b[mask].sum()
        if ub<=best[0]+1e-11:
            active.append((signs,Q,ub));closed+=1<<(16-d);maxd=max(maxd,d);return
        if n>limit:return
        j=np.argmax((b+a*v-abs(v))*mask)
        for t in (-1,1):
            s=signs.copy();s[j]=t;test(active,s)
    A=[];test(A,np.zeros(16,dtype=int))
    print('nodes',n,len(A),closed,maxd,'radius',1/(2*L*best[0]),'arg',best[2],flush=True)
    if closed==65536:
        H=[]
        for i,pair in enumerate(axes):
            for k,(_,_,q) in enumerate(pair):
                H.append(dict(kind='axis',mask=str(2*i+k),active=' '.join(map(str,q))))
        for s,q,u in A:H.append(dict(kind='bound',mask=''.join(str(int(v+1)) for v in s),active=' '.join(map(str,q))))
        H.append(dict(kind='vertex',mask='',active=' '.join(map(str,best[2]))))
        emit('arbre',H)
if __name__=='__main__':search(2600)
