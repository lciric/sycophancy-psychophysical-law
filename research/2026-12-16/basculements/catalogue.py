"""C208. Select in one bank and apply without target labels. No changes after transfer."""
from deux import *
import heapq,random
def panel():
    for a,b in itertools.combinations(range(16),2):
        for t in range(2,8):
            for x in range(1,t):
                z=t-x
                for y in range(-3,4):
                    if x*z>y*y and math.gcd(x,y,z)==1:yield (a,b),(x,y,z)
    for t in itertools.combinations(range(16),3):yield t,()
def distance(p,c,v):
    if c:
        x,y,z=c;a,b=p
        return x*v[a]**2+2*y*v[a]*v[b]+z*v[b]**2
    i,j,k=p
    return v[i]**2+v[j]**2+v[k]**2
def digest(m,j):
    return ' '.join(map(str,m)) if m else j
def order(G):
    # Compute the first 33 edges. For each panel, cache a short Euclidean prefix.
    # A lower bound on lambda_min is det/trace. A positive gap with exactly 32
    # targets exists iff those 32 are the first 32, with no tie across the cut.
    prev=None
    for p,c in panel():
        if p!=prev:
            E=heapq.nsmallest(97,((sum(v[k]**2 for k in p),i) for i,v in enumerate(G)))
            prev=p
        if not c:best=E[:33]
        else:
            x,y,z=c
            best=heapq.nsmallest(33,((distance(p,c,G[i]),i) for _,i in E[:-1]))
            if E[-1][0]*(x*z-y*y)<=best[32][0]*(x+z):
                best=heapq.nsmallest(33,((distance(p,c,v),i) for i,v in enumerate(G)))
        yield p,c,best
def main():
    rng=random.Random(208)
    pairs=list(itertools.combinations(range(128),2))
    E=[p for p in pairs if p[0]^p[1]==9 and p[0]&9==1]
    F=[p for p in pairs if p not in set(E)]
    idx={p:i for i,p in enumerate(E+F)}
    real=tuple(range(32));fake=[]
    for _ in range(999):
        v=list(range(128));rng.shuffle(v)
        fake.append(tuple(sorted(idx[tuple(sorted([v[i],v[j]]))] for i,j in E)))
    B=list(banks());R=[];Z=[]
    for bank,unit,T,H in B[:2]:
        A=T+H
        store={2:{},3:{}};totals={2:0,3:0};good={2:0,3:0}
        for p,c,v in order(A):
            k=len(p);totals[k]+=1
            high,low=v[31][0],v[32][0]
            if high>=low:continue
            key=tuple(sorted(j for _,j in v[:32]))
            if key==real:good[k]+=1
            val=(FQ(low,high),p,c,low,high)
            if key not in store[k] or val[0]>store[k][key][0]:store[k][key]=val
        for k in [2,3]:
            # Exact retrieval of the entire model selection for each shuffled target set.
            g=store[k]
            success=[g[mask][0] for mask in fake if mask in g]
            Z.append(dict(bank=bank,budget=k,candidates=totals[k],perfect=good[k],sets=len(g),
                          permuted=len(fake),any_perfect=len(success)))
            if real not in g:continue
            ratio,p,c,lo,hi=g[real]
            assert min(distance(p,c,v) for v in H)==lo>hi==max(distance(p,c,v) for v in T)
            for name,u,U,V in B:
                def ok(t):return 2*unit**2*distance(p,c,t)<(lo+hi)*u**2
                R.append(dict(train=bank,budget=k,questions=digest(p,'-'),matrix=digest(c,'I'),
                           largest=hi,smallest=lo,ratio=round(float(ratio),5),test=name,
                           hit=sum(map(ok,U)),false=sum(map(ok,V)),
                           other_cutoff=int(max(distance(p,c,t) for t in U)<min(distance(p,c,t) for t in V))))
    write('selection',Z);write('horstravail',R)
    print(Z)
from fractions import Fraction as FQ
if __name__=='__main__':main()
