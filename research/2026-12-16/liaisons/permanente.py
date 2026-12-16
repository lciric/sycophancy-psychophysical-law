"""C201. Count all perfect reassemblies of four series with the same question types per column."""
from ordre import collections
from mesures import *
import numpy as np
from itertools import permutations,product
@lru_cache(None)
def masks(n,b):
    return [i for i in range(n) if (b>>i)&1==0]
def permanent(t):
    n=len(t)
    @lru_cache(None)
    def visit(a,b,c):
        i=a.bit_count()
        if i==n:return 1
        z=0
        for j in masks(n,a):
            for k in masks(n,b):
                for l in masks(n,c):
                    if t[i,j,k,l]:z+=visit(a|1<<j,b|1<<k,c|1<<l)
        return z
    if t.all():return math.factorial(n)**3
    return visit(0,0,0)
def toy():
    A=np.zeros((3,)*4,dtype=bool)
    assert permanent(A)==0
    A[:]=True
    assert permanent(A)==216
    rng=np.random.default_rng(201)
    for _ in range(5):
        A=rng.random((3,)*4)>.4
        truth=sum(all(A[t,i[t],j[t],k[t]] for t in range(3)) for i,j,k in product(permutations(range(3)),repeat=3))
        assert truth==permanent(A)
def block(H,n):
    # Four columns in fixed order. Assignment inversion, then vote and question inversion.
    C=np.array(H)
    assert np.array_equal(C*2**24,(C*2**24).astype(np.int64))
    X=(C*2**24).astype(np.int64);assert abs(X).max()<2**55
    return np.stack([X[:,[0,2,5,7]],-X[:,[1,3,4,6]]],axis=1).reshape(n,-1,4)*np.array([1,-1,1,-1])
def analyze(a,m,l,X,seed,shuffles=False):
    n,b,d=X.shape
    assert d==4 and (X.sum(axis=-1)>0).all()
    u,v,w,z=X.transpose(2,0,1)
    H=u+v;K=w+z
    both=H[:,None,:]+K[None,:,:]
    paired=(both>0).all(axis=2)
    stable=np.flatnonzero(paired.all(axis=0))
    der=der_ok=all_ok=0;worst=n*b
    for p in permutations(range(n)):
        ok=paired[np.arange(n),p].all()
        all_ok+=int(ok);distinct=all(i!=j for i,j in enumerate(p))
        der+=int(distinct);der_ok+=int(ok and distinct)
        worst=min(worst,int((both[np.arange(n),p]>0).sum()))
    # Signed integer values prevent numerical failures at a zero.
    V=u[:,None,None,None,:]+v[None,:,None,None,:]+w[None,None,:,None,:]+z[None,None,None,:,:]
    A=(V>0).all(axis=-1)
    exact=permanent(A)
    assert exact>=all_ok>0
    f=math.factorial(n)
    tag=dict(study=a,model=m,language=l)
    row=dict(**tag,blocks=n,decisions=n*b,permutations=f,paired_all=all_ok,paired_worst=worst,
          disjoint=der,disjoint_all=der_ok,anchor_count=len(stable),anchors=' '.join(map(str,stable)),
          any_four=f**3,all_four=exact,fraction=fmt(Q(exact,f**3)),
          expected_errors=fmt(Q(int((V<=0).sum()),n**3)),
          strata_robust=int((V.min(axis=(0,1,2,3))>0).sum()),strata=b,
          worst_quartet=fmt(Q(int(V.min()),4*2**24)))
    return row
def main():
    toy()
    F=[];G=defaultdict(list)
    for a,m,l,H in collections():
        X=block(H,6 if a=='C176' else 4)
        F.append(analyze(a,m,l,X,0));G[a,l].append(X)
    for (a,l),L in G.items():
        F.append(analyze(a,'joint',l,np.concatenate(L,axis=1),0))
    F.append(analyze('C176','joint','both',np.concatenate(G['C176','fr']+G['C176','en'],axis=1),0))
    for v in F:
        print(*[v[k] for k in ('study','model','language','paired_all','disjoint_all','anchor_count','all_four','any_four','expected_errors','strata_robust')])
    write('permanentes',F)
if __name__=='__main__':main()
