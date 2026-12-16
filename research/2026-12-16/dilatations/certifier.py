"""Proof checker for the shared calibration. Standard library only, no optimization solver."""
from couverture import *
def primal(X,d,mode,K):
    rows=[r for r in read('cycles') if r['mode']==mode]
    C=[(r['bank'],int(r['i']),int(r['j'])) for r in rows]
    assert len(C)==len(X)==12 and {k for k,i,j in C}==set(X)
    assert all(0<=i<j<36 for k,i,j in C)
    L,V=sums(X,mode,C)
    r=[a for a in read('exact') if a['mode']==mode]
    assert [int(a['start']) for a in r]==L[:-1] and [int(a['end']) for a in r]==L[1:]
    assert all(int(a['unit'])==d and Q(a['ratio'])==K for a in r)
    t=[Q(a['fraction']) for a in r]
    assert min(t)>=0 and max(t)==1
    for a,v in zip(rows,V,strict=True):
        x=sum(b*z for b,z in zip(v,t,strict=True))
        assert x<0 and sum(v)>0
        assert Q(a['gap'])==sum(v)+(K-1)*x<=0
    print(mode,'12 feasible rivals at',K,fmt(K))
def bound3(X,mode,c,K,opts,w):
    out=[]
    for r in opts:
        D=sums(X,mode,(*c,r))[1]
        lower,_,_=add_weight(combine(D[:-1],w),D[-1])
        if lower<K:out.append(r)
    return out
def lower(X,mode,K):
    opts,miss=forced(X,mode,K)
    assert not miss
    C=core(mode)
    s=opts['smol_sgd_83_36']
    if mode=='common':
        assert not bound3(X,mode,C,K,s,[1,1])
        return
    U,V=[bound3(X,mode,C,K,opts['pythia_sgd_'+str(j)+'_36'],[1,1]) for j in (31,83)]
    print('surviving Pythia options',len(U),len(V))
    left=[]
    for p,q in itertools.product(U,V):
        D=sums(X,mode,(*C,p,q))[1]
        if any(ratio(combine(D,[a,a,b,c]))>=K for a in (1,2) for b in range(10) for c in range(10)):continue
        left.append((p,q))
    print('unresolved tuples',len(left),left[:1])
    for p,q in left:
        B=bound3(X,mode,(*C,p,q),K,s,[1,1,1,4])
        B=bound3(X,mode,C,K,B,[1,1])
        if B:print('residual',len(B),B[:2])
        for r in B:
            D=sums(X,mode,(*C,p,q,r))[1]
            assert any(ratio(combine(D,[a,a,b,c,e]))>=K for a in (1,2) for b,c,e in itertools.product(range(11),repeat=3)),r
def main():
    dataset={k:(*dyadic(X),Y) for k,X,Y in samples()}
    for mode,K in [('common',Q(3510489,26741)),('odd',Q(20624383,40296))]:
        d,X=grid(dataset,mode)
        primal(X,d,mode,K)
        lower(X,mode,K)
        print(mode,'matching lower bound',K)
if __name__=='__main__':main()
