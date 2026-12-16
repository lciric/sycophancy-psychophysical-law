"""C201. Complete test of rank-only decoding, stability of group averages and perturbation thresholds."""
from sparse import *
from transposer import versions,data
from cube import coef
K=range(8)
def collections():
    for m,l in itertools.product(MODELS,LANG):
        yield 'C176',m,l,[x[0] for x in bank(m,l)]
    for m in versions:yield 'C169',m,'fr',[x[0] for x in data(m)]
def relative(H):
    for Y in H:
        ranks=[sum(y<x for y in Y) for x in Y]
        for k in K:yield [ranks[k^j] for j in K],[(x>0)-(x<0) for x in [Y[k^j] for j in K]],parity(k)
def collisions(H):
    B=list(relative(H))
    for n in range(1,9):
        for P in itertools.combinations(K,n):
            for anchor in (0,1):
                group=defaultdict(list)
                for i,(r,s,y) in enumerate(B):
                    q=[r[j] for j in P]
                    sig=tuple(sum(v<u for v in q) for u in q)
                    if anchor:sig+=tuple(s[j] for j in P)
                    group[sig].append(i)
                tally=0;bad=0;example=[]
                for ix in group.values():
                    a=[i for i in ix if B[i][2]>0];b=[i for i in ix if B[i][2]<0]
                    if not a or not b:continue
                    bad+=1;tally+=min(len(a),len(b))
                    if not example:example=[a[0],b[0]]
                yield dict(cost=n,queries=ints(P),anchor=anchor,patterns=len(group),
                           ambiguous=bad,unavoidable=tally,example=ints(example))
def sharp(y,t,odd):
    c=Counter()
    for x,g in zip(y,t,strict=True):
        if odd:c[abs(x)]+=g*sg(x)
        else:c[x]+=g
    if odd:c[0]+=0
    assert sum(t)==0
    levels=sorted(c)
    raw=sum(x*g for x,g in zip(y,t))
    assert raw>0
    W=[];total=sum(c.values())
    for i in range(len(levels)-1):
        a,b=levels[i:i+2]
        total-=c[a]
        W.append(total*(b-a))
    assert sum(W)==raw
    neg=-sum(min(v,0) for v in W)
    return 1+raw/neg if neg else None
def display(k):return 'inf' if k is None else fmt(k)
def stats(a,m,l,H):
    B=[]
    for i,X in enumerate(H):
        X=list(map(Q,X));alpha=coef(X,7);beta=coef(X,2)
        assert alpha>abs(beta)
        for group,U in [('all',list(K)),('plus',[0,2,5,7]),('minus',[1,3,4,6])]:
            Y=[X[k] for k in U];T=[parity(k) for k in U]
            q=sum(v*t for v,t in zip(Y,T))/len(U)
            assert q==alpha+{'all':0,'plus':1,'minus':-1}[group]*beta
            A=sharp(Y,T,False);C=sharp(Y,T,True)
            if C is not None:assert A is not None and A<=C
            def sat(k):return float(sum(math.tanh(v*k/2)*z for v,z in zip(Y,T)))/len(U)
            def power(k):return int(sg(sum(v**k*z for v,z in zip(Y,T))))
            B.append(dict(study=a,model=m,language=l,unit=i,group=group,margin=fmt(q),exact=str(q),
                  K=display(A),K_exact=str(A),K_odd=display(C),K_odd_exact=str(C),
                  half=fmt(sat(.5)),prob=fmt(sat(1)),twice=fmt(sat(2)),p3=power(3),p7=power(7)))
    return B
def main():
    H=[];Z=[]
    for a,m,l,V in collections():
        if a=='C176':H+=V
        Z+=stats(a,m,l,V)
    assert len(Z)==1056
    write('stabilite',Z)
    for a in ('C176','C169'):
        for sub in ('all','planes'):
            L=[r for r in Z if r['study']==a and (r['group']=='all')==(sub=='all')]
            print(a,sub,len(L),min(float(r['margin']) for r in L),
               {k:sum(r[k]=='inf' for r in L) for k in ('K','K_odd')},
               {k:sum(float(r[k])<=0 for r in L) for k in ('half','prob','twice','p3','p7')},flush=True)
    records=list(collisions(H));write('rangs',records)
    for a in (0,1):
        for n in range(1,9):
            V=[r['unavoidable'] for r in records if r['anchor']==a and r['cost']==n]
            print(a,n,min(V),V.count(0),len(V),flush=True)
if __name__=='__main__':main()
