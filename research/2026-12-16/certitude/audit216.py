"""C216. Exact audit against all assignments under one common, fixed affine model."""
from graphe import *
from random import Random
def acyclic(G,rows):
    active=set(rows)
    while active:
        last={i for i in active if len(G[i]&active)==1}
        if not last:return False
        active-=last
    return True
def cuts(G,c):
    for k in range(len(c)):
        Q=[p for p in itertools.combinations(c,k) if acyclic(G,set(c)-set(p))]
        if Q:return Q
    raise AssertionError
def naming(Z,I):
    # Seven columns, including the unknown constant, must be distinct up to sign.
    return bool(I) and len({tuple(z[j]*Z[I[0]][j] for z in [Z[i] for i in I]) for j in range(6)}|{(1,)*len(I)})==7
def pin(Z,I,possible,H):
    if not naming(Z,I):return False
    # In any rival, queried rows are assigned mutually isometric positions.
    B={i:possible[i].copy() for i in I}
    changed=True
    while changed:
        changed=False
        for i in I:
            if len(B[i])==1:continue
            bad=[v for v in B[i] if v!=i and any(not any(H[v][w]==H[i][j] for w in B[j]) for j in I if i!=j)]
            if bad:
                B[i].difference_update(bad);changed=True
    return all(B[i]=={i} for i in I)
def solve(Z,G,t,k):
    C=components(G);assert max(map(len,C))<=9
    M=[cuts(G,c) for c in C if len(c)>1]
    n=sum(len(v[0]) for v in M)
    A={i:G[i]&set(c) for c in C for i in c}
    H=[[ham(x,y) for y in Z] for x in Z]
    R=Random(21600+14*t+k)
    best=max(n,4)
    for count in range(best,best+5):
        for it in range(450):
            core=[i for v in M for i in R.choice(v)]
            complement=[i for i in range(64) if i not in core and (it%2 or len(A[i])==1)]
            if len(complement)<count-n:continue
            I=sorted(core+R.sample(complement,count-n))
            if pin(Z,I,A,H):
                assert acyclic(G,set(range(64))-set(core))
                return dict(known=n,lower=best,upper=count,exact=int(count==best),known_set=string(sorted(core)),witness=string(I),
                         assignments=math.prod(permanent(G,c) for c in C))
    raise AssertionError((t,k,n))
def permanent(G,c):
    D={0:1}
    for i in c:
        L=Counter()
        for v,r in D.items():
            for j in G[i]&set(c):
                if not ((v>>j)&1):L[v|(1<<j)]+=r
        D=L
    assert len(D)==1
    return next(iter(D.values()))
def main():
    # A directed 3-cycle needs an audit despite admitting no single transposition.
    G=[{0,1},{1,2},{2,0}]
    assert len(cuts(G,(0,1,2))[0])==1 and permanent(G,(0,1,2))==2
    H=[]
    for t,k,Z,y,q,G in graphs():
        if t==2:continue
        r=solve(Z,G,t,k)
        ok=all(ham(Z[i],Z[j])==(y[i]^y[j]).bit_count() for i,j in pairs(64))
        H.append(dict(model=t,face=k,truth=int(ok),**r))
        print(t,k,r['known'],r['lower'],r['upper'],r['assignments'],flush=True)
    emit('audit216',H)
if __name__=='__main__':main()
