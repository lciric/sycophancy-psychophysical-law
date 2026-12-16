"""Exact minimax accuracy for bijective decisions on unions of complete petals with a common core."""
from losange import *
from functools import lru_cache
def rosette(V,c):
    core=sum(1<<i for i in digits(c) if V[i]==c)
    pet=c^core
    parts=[]
    while pet:
        i=next(digits(pet))
        p=V[i]^core
        if not (p&pet)==p or not all(V[j]==V[i] for j in digits(p)):return
        parts.append(p)
        pet^=p
    return core,parts
def value(r,m):
    if not m:return Q(1),[]
    assert r>0 and len(m)>=2 and min(m)>0
    @lru_cache(None)
    def f(j,left):
        if j==len(m):return (Q(0),()) if not left else (math.inf,())
        def option(t):
            a=m[j]+t
            s,w=f(j+1,left-t)
            return s+Q(m[j],a)+Q(t*t,r*a),(t,)+w
        return min(option(t) for t in range(left+1))
    v,b=f(0,r)
    # Symmetric probability on feasible bijections with these multiplicities.
    dist=[]
    n=sum(m)+r
    for j,(k,t) in enumerate(zip(m,b)):
        a=k+t
        row=[Q(int(i==j),a) for i,x in enumerate(m) for _ in range(x)]+[Q(t,r*a)]*r
        assert sum(row)==1 and Q(1,a)>=Q(t,r*a)
        dist+=[row]*a
    assert len(dist)==n and all(sum(z)==1 for z in zip(*dist))
    assert sum(sum(x*y for x,y in zip(row,row)) for row in dist)==v
    return v,b
def main():
    H=[]
    assert value(2,(1,1))[0]==Q(3,2) and value(18,(1,)*18)[0]==Q(19,2)
    for key,X,Y in samples():
        A,d=dyadic(X)
        for odd in (0,1):
            E=graph(A,odd)
            cuts=sorted(set(E)|{Q(1)})
            for k,hi in zip(cuts,cuts[1:]+[math.inf]):
                V=adj(E,k)
                shapes=[rosette(V,c) for c in components(V)]
                if any(s is None for s in shapes):continue
                q=0;z=Q(0);w=[]
                for core,petals in shapes:
                    a,t=value(core.bit_count(),tuple(c.bit_count() for c in petals))
                    z+=a;q+=max(1,len(petals))
                    if petals:w.append(' '.join(map(str,[core,*petals]))+' / '+pack(t))
                assert z<=q
                H.append(dict(bank=key,odd=odd,lo=str(k),hi=str(hi),free=q,bijective=str(z),gap=str(q-z),witness=' | '.join(w)))
    print('covered',len(H),'gaps',sum(r['gap']!='0' for r in H))
    print(max(H,key=lambda r:Q(r['gap'])))
    print(next(r for r in H if r['bank']=='pythia_sgd_31_36' and r['lo']=='72494/53537'))
    write('bijection',H)
if __name__=='__main__':main()
