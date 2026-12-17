"""C210. Can a single fixed scalar per network identify and orient an exchange?"""
from source import *
from explore import banks
from math import gcd
import bisect,random
N=128
def code(i,j):
    if i^j!=9:return 0
    return {1:1,8:-1}.get(i&9,0)
def target(i,j,k):return code(i,j) or 2*code(i,k) or 3*code(j,k)
def encode(b,i,j,k):return (b<<21)|(i<<14)|(j<<7)|k
def decode(x):return x>>21,(x>>14)&127,(x>>7)&127,x&127
def ratio(u,v):
    assert 0<u<v<1<<24
    g=gcd(u,v)
    return (u//g<<24)|(v//g)
def uv(k):return k>>24,k&16777215
def gap(a,b):
    x,y=uv(a);z,t=uv(b)
    return z*y-x*t,y*t
def data0():
    B=list(banks());Y=[]
    for b,(n,s,T,G) in enumerate(B):
        # Recover only question zero, independently check every stored difference.
        v=[0]+[-d[0] for d in G[:127]]
        assert len(set(v))==128
        for pool,hit in [(G,False),(T,True)]:
            it=iter(pool)
            for i,j in itertools.combinations(range(128),2):
                if bool(code(i,j))==hit:assert v[i]-v[j]==next(it)[0]
            assert next(it,None) is None
        Y.append(v)
    # Use the absolute readings for perturbations prior to computing differences.
    from triade import readbanks
    V=[]
    for b,(n,M,_) in enumerate(readbanks()):
        s=B[b][1];v=[int(M[i][0]*s) for i in range(128)]
        assert all(x-v[0]==y for x,y in zip(v,Y[b]))
        V.append(v)
    return V
def rows(v,b):
    t=sorted(range(len(v)),key=v.__getitem__)
    assert len(set(v))==len(v)
    for i,j,k in itertools.combinations(t,3):
        yield (ratio(v[j]-v[i],v[k]-v[i]),encode(b,i,j,k),target(i,j,k))
def classify(r,L,U,C):
    i=bisect.bisect_right(L,r)-1
    return C[i] if i>=0 and r<U[i] else 0
def main():
    # An uncalibrated pair carrying the positive exchange cannot be told
    # from an arbitrary increasing negative pair. The third value is essential.
    assert code(1,8)==1 and code(1,9)==0 and ratio(1,4)==ratio(5,20)
    assert target(1,8,2)==1 and target(8,3,1)==-2
    V=data0();M={};P={};dupes=[];edges=[];Npos=0
    for b,v in enumerate(V[:2]):
        for key,x,y in rows(v,b):
            if key in M:
                dupes.append((M[key],x))
                assert y==target(*decode(M[key])[1:])==0
            else:M[key]=x
            if y:
                assert key not in P
                P[key]=y;Npos+=1
    assert len(M)+len(dupes)==682752 and Npos==8064
    K=sorted(M,key=lambda k:(k>>24)/(k&16777215))
    # Float sorting is checked with exact integers at every adjacency.
    g,h=1,1;lower=upper=None
    L=[];U=[];C=[];tot=0;band=1
    for i,r in enumerate(K):
        cls=P.get(r,0);prev=P.get(K[i-1],0)
        if i:
            a,d=gap(K[i-1],r);assert a>0
            if cls!=prev and a*h<g*d:g,h=a,d;lower=K[i-1];upper=r
        if not cls:continue
        u,v=uv(r)
        if cls!=prev:
            l,w=uv(K[i-1]) if i else (0,1)
            L.append(F(u*w+l*v,2*v*w));C.append(cls)
        if i==len(K)-1 or cls!=P.get(K[i+1],0):
            l,w=uv(K[i+1]) if i+1<len(K) else (1,1)
            U.append(F(u*w+l*v,2*v*w))
        if not prev:tot+=1
    assert len(C)==len(U)==len(L)
    delta=F(g,h)
    order_margin=min(F(*uv(K[0])),1-F(*uv(K[-1])))
    assert delta>0 and delta/2<order_margin
    for key in [lower,upper]:
        b,i,j,k=decode(M[key]);a,c=uv(key)
        edges.append(dict(bank=b,low=i,mid=j,high=k,u=a,v=c,label=P.get(key,0),
                     shortest=V[b][j]-V[b][i],longest=V[b][k]-V[b][i]))
    Z=[]
    for d,e in dupes:
        Z.append(dict(first=' '.join(map(str,decode(d))),second=' '.join(map(str,decode(e)))))
    W=[]
    for r,y in sorted(P.items()):
        a,b=uv(r);W.append(dict(numerator=a,denominator=b,decision=y))
    write('table',W);write('collisions',Z);write('proches',edges)
    # Train anew after a uniform permutation of history assignments, on the full support.
    # Only repeated records need a test; every singleton can be relabelled freely.
    rng=random.Random(210);counts=[]
    for it in range(999):
        H=[list(range(128)),list(range(128))]
        for t in H:rng.shuffle(t)
        def pred(e):
            b,i,j,k=decode(e)
            return target(H[b][i],H[b][j],H[b][k])
        counts.append(sum(pred(x)!=pred(y) for x,y in dupes))
    B=[dict(triples=682752,unique=len(M),collisions=len(dupes),targets=Npos,
        yes_intervals=tot,oriented_intervals=len(C),order_margin=str(order_margin),gap=str(delta),
        source_radius=str(delta/4),ratio_radius=str(delta/2),permutations=len(counts),perfect=counts.count(0))]
    print(B,edges,flush=True)
    write('une',B)
    # Nearest observed class extends the exact lookup. Bracket by rational midpoints.
    # Ordered boundary arrays are disjoint; binary search is checked at each training key.
    def fast(k):
        x,y=uv(k)
        i=bisect.bisect_right(Lfloat,x/y)-1
        while i>=0 and x*L[i].denominator<y*L[i].numerator:i-=1
        while i+1<len(L) and x*L[i+1].denominator>=y*L[i+1].numerator:i+=1
        if i<0:return 0
        return C[i] if x*U[i].denominator<y*U[i].numerator else 0
    Lfloat=list(map(float,L))
    assert all(fast(r)==P.get(r,0) for r in K)
    metrics=[]
    for b,v in enumerate(V):
        tests=[]
        if b<2:
            tests=[('other_exact',lambda r:P.get(r,0) if r in M and decode(M[r])[0]!=b else 0)]
        else:
            tests=[('exact',lambda r:P.get(r,0)),('nearest',fast)]
        for label,rule in tests:
            n=hit=fp=wrong=0
            for key,_,y in rows(v,b):
                a=rule(key);n+=1
                hit+=int(y!=0 and a==y);fp+=int(y==0 and a!=0);wrong+=int(y!=0 and a!=0 and a!=y)
            metrics.append(dict(bank=b,rule=label,N=n,targets=4032,hit=hit,false=fp,wrong=wrong))
    write('externe',metrics)
    print(metrics)
if __name__=='__main__':main()
