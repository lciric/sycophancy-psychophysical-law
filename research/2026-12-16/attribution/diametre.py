"""C210. Sharp, finite, gain-invariant diameter alarms, including empty targets."""
from source import *
from explore import init,bits,ALL,banks
from deux import q
def panel(b,p):
    if p=='ellipse':
        name,unit,T,R=list(banks())[b]
        P=list(itertools.combinations(range(128),2))
        A=[(i,j) for i,j in P if i^j==9 and i&9==1]
        B=[u for u in P if u not in set(A)]
        return tuple(sorted((q(d),1<<i|1<<j) for d,(i,j) in zip(V,I)) for V,I in [(T,A),(R,B)])
    return init(b,p)
def thresh(T,R):
    return F(R[0][0],R[-1][0])
def largest(E,A,p,t,seed=0):
    # Tighter independent-set bound by greedy colouring in the short-edge graph.
    u,v=bits(p)
    C=A[u]&A[v]
    if C.bit_count()+2<=seed.bit_count():return seed,0
    best=seed;nodes=0
    def search(P,B):
        nonlocal best,nodes
        nodes+=1
        if B.bit_count()>best.bit_count():best=B
        if P.bit_count()+B.bit_count()<=best.bit_count():return
        Q=P;L=[];col=0
        while Q:
            col+=1;avail=Q
            while avail:
                a=avail&-avail;e=a.bit_length()-1
                Q^=a;avail&=~(A[e]|a)
                L.append((col,a,e))
        for c,a,e in reversed(L):
            if c+B.bit_count()<=best.bit_count():break
            search(P&A[e],B|a)
            P^=a
    search(C,p)
    return best,nodes
def limit(T,G,r):
    assert T[-1][0]<G[0][0] and 0<r<1
    E=sorted(T+G)
    assert len(E)==8128 and E[0][0]>0
    best=0;nodes=0;targets=0
    for t,p in reversed(T):
        if t*r.denominator>=E[-1][0]*r.numerator:
            best=ALL;break
        A=[0]*128
        for d,m in E:
            if d*r.numerator>t*r.denominator:break
            a=m&-m;b=m-a
            A[a.bit_length()-1]|=b;A[b.bit_length()-1]|=a
        best,n=largest(E,A,p,t,best)
        targets+=1;nodes+=n
    Dmax=max(d for d,m in E if m&best==m)
    dist,h=max((t,m) for t,m in T if m&best==m)
    assert F(dist,Dmax)>=r
    return dict(max_fail=best.bit_count(),max_distance=Dmax,hidden=dist,target=' '.join(map(str,bits(h))),
                nodes=nodes,tested=targets,witness=' '.join(map(str,bits(best))))
def main():
    R=[];W=[]
    # Challenge a presumed scale-free separator with identical normalized two-point records.
    assert F(2,2)==F(9,9)
    for name,p in [('triplet',(0,8,14)),('ellipse','ellipse'),('sgd_chosen',(0,11,13)),('adam_chosen',(3,4,8))]:
        Z=[panel(b,p) for b in both]
        A=[thresh(*q0) for q0 in Z]
        for b,(T,G) in enumerate(Z):
            W.append(dict(panel=name,bank=b,min_rival=G[0][0],max_rival=G[-1][0],max_target=T[-1][0],
                     diameter=' '.join(map(str,bits(G[-1][1]))),rival=' '.join(map(str,bits(G[0][1]))),
                     upper=str(A[b]),lower=str(F(T[-1][0],G[-1][0]))))
            for purpose,r in [('own',A[b]),('common',min(A)),('other',A[1-b])]:
                key=dict(panel=name,bank=b,threshold=purpose,ratio=str(r))
                if r>A[b]:
                    v=dict(max_fail=128,max_distance=G[-1][0],hidden='',target='',nodes=0,tested=0,witness='all')
                    reason='false positive'
                else:
                    v=limit(T,G,r)
                    reason='false negative'
                R.append(dict(**key,**v,reason=reason))
                print(name,b,purpose,v['max_fail'],v['nodes'],flush=True)
    write('diametres',R);write('echelles',W)
if __name__=='__main__':main()
