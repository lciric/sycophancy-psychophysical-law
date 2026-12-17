"""C209. Narrowing search bias, transfer and random loss of histories."""
from coupes import *
import random
def verify(f):
    folder=D.parent/'basculements'
    P={p:h for h,p in (s.split('  ',1) for s in (folder/'SHA256SUMS').read_text('utf8').splitlines())}
    raw=(folder/f).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==P[f]
    return list(csv.DictReader(raw.decode().splitlines()))
def subtest(T,G,B,match):
    # Independent exhaustive enumeration on 10 histories. Graph vertices
    # outside B have no distances in the restricted bank, so only retained
    # endpoints are used here.
    t=[e for e in T if e[1]&B==e[1]]
    g=[e for e in G if e[1]&B==e[1]]
    vertices=list(bits(B));n=len(vertices)
    assert t and g and len(t)+len(g)==n*(n-1)//2
    best=0;ok=bad=tried=0
    for A in range(1<<n):
        U=sum(1<<i for k,i in enumerate(vertices) if A>>k&1)
        if not any(U&m==m for _,m in t) or not any(U&m==m for _,m in g):continue
        tried+=1
        L=[(v,m) for v,m in t+g if m&U==m]
        k=sum(m&U==m for _,m in t)
        # Exact ratio maximization independently of the sweep.
        from fractions import Fraction
        def eligible(r):
            return not match or len(set(i for _,m in L[:r] for i in bits(m)))==2*r
        idx=max((r for r in range(1,len(L)) if eligible(r)),key=lambda r:Fraction(L[r][0],L[r-1][0]))
        assert evaluate(t,g,U,match)['predicted']==idx
        if idx>k:best=max(best,U.bit_count());bad+=1
        else:ok+=1
    # Restrict the search to these vertices without renaming them.
    maximum=clique(t,g,match,universe=B)[0]
    assert maximum==best
    return dict(n=n,matching=int(match),eligible=tried,late_fail=bad,max_bad=best,solver=maximum)
def main():
    H=verify('horstravail.csv');C=verify('selection.csv')
    N=math.factorial(128)//(math.factorial(64)*2**32*math.factorial(32))
    P=[];R=[];Z=[]
    rng=random.Random(209)
    for i,bank in enumerate(['smol_strong','smol_adam']):
        T,G=init(i)
        entry,=[s for s in H if s['budget']=='3' and s['train']!=bank and s['test']==bank]
        assert entry['questions']==['3 4 8','0 11 13'][i]
        src,=[s for s in C if s['bank']==bank and s['budget']=='3']
        assert int(src['candidates'])==560
        P.append(dict(bank=bank,sets=src['sets'],possible=N,full_reselect=float(int(src['sets'])/N),
                      rerun=src['permuted'],success=src['any_perfect']))
        T0,G0=init(i,(0,8,14))
        assert max(v for v,m in T0)<700000000<min(v for v,m in G0)
        from deux import q
        _,_,t,g=list(banks())[i]
        assert max(map(q,t))<145000000<min(map(q,g))
        # Deliberately include difficult cases for the small exhaustive check.
        seed=SEEDS[i][1]
        a=next(m for v,m in T[::-1] if m&seed==m)
        b=next(m for v,m in G if m&seed==m)
        S=a|b
        for k in bits(seed^S):
            if S.bit_count()==8:break
            S|=1<<k
        for k in bits(ALL^seed):
            if S.bit_count()==10:break
            S|=1<<k
        for match in both:Z.append(dict(bank=bank,**subtest(T,G,S,match)))
        # Every target remains shorter than every rival after restriction.
        # The two fixed thresholds therefore remain exact, including on empty sets.
        for n in [116,80,37,19,10]:
            r=dict(bank=bank,survivors=n,repetitions=256,no_target=0,exact=0,match_exact=0,fp=0,fn=0)
            for _ in range(r['repetitions']):
                B=sum(1<<i for i in rng.sample(range(128),n));nt=sum(m&B==m for v,m in T)
                if not nt:
                    r['no_target']+=1
                    continue
                z=evaluate(T,G,B,False);z1=evaluate(T,G,B,True)
                r['exact']+=int(z['predicted']==nt);r['match_exact']+=int(z1['predicted']==nt)
                r['fp']+=int(z['FP']>0);r['fn']+=int(z['FN']>0)
            assert r['exact']+r['fp']+r['fn']+r['no_target']==r['repetitions']
            R.append(r)
    write('pertes',R);write('nul',P);write('petits',Z)
    print(P,Z)
if __name__=='__main__':main()
