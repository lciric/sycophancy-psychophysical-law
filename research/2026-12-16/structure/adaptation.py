"""C215. Exact prefix packing, two indistinguishable histories, and a one-fault audit."""
from cles import *
def packing():
    # Modulo complement use even weights (length five), WLOG containing the zero class.
    A=[x for x in range(32) if x.bit_count()==2]
    H=[]
    for n in range(1,8):
        W=[v for v in itertools.combinations(A,n-1) if all((a^b).bit_count()==2 for a,b in itertools.combinations(v,2))]
        H.append(dict(columns=n,packings=len(W),example=' '.join(map(str,(0,)+W[0])) if W else ''))
    assert H[4]['packings']==5 and H[5]['packings']==H[6]['packings']==0
    return H
def worse(V,k):
    idx,_=tables(k)
    a,b=[i for i,p in enumerate(V) if p not in idx][:2]
    return a,b
def decode(Z):
    # Querying every row once determines the face, even with one arbitrary lie.
    K=[(i,c) for i in range(7) for c in (0,1) if sum((a>>i)&1==c for a in Z)>=63]
    assert len(K)==1
    i,c=K[0]
    Y={a for a in range(128) if (a>>i)&1==c}
    if set(Z)==Y:return Z,None
    u,=Y-set(Z)
    a=Z.copy()
    if set(Z)-Y:
        t,=set(Z)-Y
        a[Z.index(t)]=u
        return a,None
    t,=[k for k,v in Counter(Z).items() if v==2]
    r,s=[j for j,z in enumerate(Z) if z==t]
    def finish(reply):
        assert reply in [t,u]
        a[r if reply==u else s]=u
        return a
    return finish,r
def main():
    H=packing()
    V=list(itertools.product([0,1],repeat=6));Y=[sum(a<<i for i,a in enumerate([1]+list(p))) for p in V]
    for k in (4,7):
        a,b=worse(V,k);A=Y.copy();A[a],A[b]=A[b],A[a]
        t=trials(V,A,k)
        assert not t['abstain'] and t['correct']==62 and same(V,A)>0
    # The worst case may be reduced by relabelling coordinates and permuting rows.
    assert decode(Y)==(Y,None)
    C=Counter()
    for i,z in enumerate(Y):
        for other in range(128):
            if other==z:continue
            X=Y.copy();X[i]=other
            R,j=decode(X)
            assert (R if j is None else R(Y[j]))==Y
            C[64+(j is not None)]+=1
    assert C=={64:4096,65:4032}
    for t in range(0,4):
        assert t+63*max(t,3-t)>=127
    emit('prefixe',H)
    emit('audit', [dict(calls=n,corruptions=C[n]) for n in (64,65)])
if __name__=='__main__':main()
