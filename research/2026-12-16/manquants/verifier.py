"""C212. Standard library only, independent of the optimizers. Verifies finite certificates."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'transport'))
from registre import banks,F,itertools,csv,read,sign
from functools import lru_cache
def rows(f):
    with open(ROOT/(f+'.csv'),encoding='utf8') as stream:return list(csv.DictReader(stream))
def vec(s):return [int(x) for x in s.split()]
def dot(a,b):
    assert len(a)==len(b)
    return sum(x*y for x,y in zip(a,b))
def sub(a,b):
    assert len(a)==len(b)
    return [x-y for x,y in zip(a,b)]
def norm(a):return sum(abs(x) for x in a)
def labels(i):return [2*((i>>j)&1)-1 for j in range(7)]
def design(i,k):
    z=labels(i)
    if k=='two':return z+[x*y for x,y in itertools.combinations(z,2)]
    if k=='weak':return z+[(z[0]-z[3])*z[j] for j in [1,2,4,5,6]]
    assert k=='free'
    return [int(j==i) for j in range(128)]
@lru_cache(None)
def scaled():
    M=[b['A'] for b in banks()]
    scale=max(F(x).denominator for b in M for row in b for x in row)
    V=[[[int(x*scale) for x in r] for r in b] for b in M]
    assert all(v/scale==x for b,c in zip(V,M) for y,z in zip(b,c) for v,x in zip(y,z))
    return V,scale
def positive():
    V,L=scaled()
    def proof(z,slopes,compact):
        models=z['models'];tag=z['tag']
        cols=[r for r in slopes if (r['models'],r['tag'])==(models,tag)]
        assert list(map(lambda r:int(r['i']),cols))==list(range(len(design(0,tag))))
        assert all(len(vec(r['values']))==16 for r in cols)
        G=[design(i,tag) for i in range(128)]
        A=[[dot(q,c) for c in zip(*(vec(r['values']) for r in cols))] for q in G]
        p=[dot(q,vec(z['constants'])) for q in G] if compact else vec(z['prices'])
        assert len(p)==128
        # The scale 2^32 is common to prices and slopes.
        assert int(z['scale'])==32
        d=F(z['radius']);u,v=int(z['row']),int(z['other'])
        hit=False;cnt=0
        for e,m in enumerate(models[1:]):
            for i,X in enumerate(V[int(m)]):
                c=dot(A[i],X)+L*p[i]
                for j in range(128):
                    if i==j:continue
                    gain=c-dot(A[j],X)-L*p[j];cnt+=1
                    size=norm(sub(A[i],A[j]))
                    assert gain>0 and gain*d.denominator>=size*L*d.numerator
                    if 128*e+i==u and j==v:
                        assert size>0 and F(gain,size*L)==d
                        hit=True
        assert hit
        print('score',models,tag,'compact',int(compact),cnt,flush=True)
    for k,target,slopes in [(1,'compact','coefficients'),(0,'lecture','pentes')]:
        M=rows(target)
        assert any(z['models']=='m012' and z['tag']=='two' for z in M)
        for z in M:proof(z,rows(slopes),k)
def checkrows(A,tag,h,w):
    if tag=='collision':
        assert len(w)==len(h)==17 and min(w)>0 and len(set(h))==len(h)
        assert all(dot(w,y)==0 for y in zip(*(A[i] for i in h)))
    else:
        assert tag=='success' and len(w)==16 and min(dot(w,r) for r in A)>0
def weakcases():
    V,L=scaled();H=rows('opposition');assert len(H)==147
    for z in H:
        m=list(map(int,z['models'][1:]));a,b=int(z['a']),int(z['b'])
        mask=(1<<a)|(1<<b)
        T=[(i,u,v) for i in range(128) if labels(i)[a]>0>labels(i)[b] for u,v in itertools.product(m,repeat=2)]
        R=[sub(V[u][i],V[v][i^mask]) for i,u,v in T]
        h=[T.index(tuple(map(int,t.split('.')))) for t in z['support'].split()]
        checkrows(R,z['result'],h,vec(z['values']))
    W=rows('unlot');assert len(W)==511
    grouped=set();cases=set()
    for z in W:
        g=list(map(int,z['optimizer']));k=z['kind'];j=int(z['j'])
        assert len(g)==128 and max(g)<=1
        if k=='parity':
            assert g==[(i&(j//2)).bit_count()%2^(j%2) for i in range(128)]
            f=tuple(g[i] for i in range(128) if (i&9) in [1,8])
            grouped.add(f)
            if z['state']=='collision':cases.add(f)
        T=[i for i in range(128) if i&9==1]
        A=[sub(V[g[i]][i],V[g[i^9]][i^9]) for i in T]
        checkrows(A,z['state'],vec(z['positions']),vec(z['values']))
    assert len(grouped)==128 and len(cases)==2
    print('orientations',len(H),len(W),len(grouped),len(cases),flush=True)
def certificate(s):
    V,L=scaled()
    Z=[z for z in read('tables') if z['task']=='external' and z['panel']=='all' and int(z['s'])==s]
    assert [int(r['id']) for r in Z]==list(range(128))
    A=[vec(z['values']) for z in Z]
    diff=[[sub(x,y) for y in A] for x in A]
    G=[[[dot(d,v) for d in row] for row,v in zip(diff,B)] for B in V[:2]]
    D=[[norm(d) for d in line] for line in diff]
    K=[z for z in rows('frontiere') if int(z['source'])==s]
    assert F(K[0]['spread'])==0 and F(K[-1]['radius'])==0
    P={(F(z['spread']),int(z['side'])):vec(z['dual']) for z in rows('potentiels') if int(z['source'])==s}
    prev=None
    for z in K:
        x=F(z['spread']);y=F(z['radius'])*(2**19)
        assert 0<=x<=1 and y>=0
        for u in (0,1):
            p=P[x,u]
            for i in range(128):
                for j in range(128):
                    v=G[u][i][j];h=max(0,v-G[1-u][i][j])
                    # Scale of p from frontiere.py uses 2^19 for observations.
                    rhs=(v*x.denominator-h*x.numerator)*y.denominator*2**19
                    rhs-=D[i][j]*y.numerator*x.denominator*L
                    assert (p[j]-p[i])*L<=rhs
        def value(u,c,t):
            pairs=list(zip(c,c[1:]+c[:1]))
            assert len(c)==len(set(c))>1
            g=sum(G[u][i][j] for i,j in pairs)
            shift=sum(max(G[u][i][j]-G[1-u][i][j],0) for i,j in pairs)
            size=sum(D[i][j] for i,j in pairs)
            return (g-t*shift)/(size*L)
        u=int(z['side']);c=vec(z['cycle'])
        assert value(u,c,x)==F(z['radius'])
        if prev is not None:
            a,r,j,b=prev
            assert a<x and (value(j,b,x)==F(z['radius']) or value(u,c,a)==r)
        prev=x,F(z['radius']),u,c
    print('frontier',s,len(K),flush=True)
def main():
    if not __debug__:raise RuntimeError('Assertions required')
    assert labels(1)==[1,-1,-1,-1,-1,-1,-1]
    weakcases()
    for s in (0,1):certificate(s)
    positive()
if __name__=='__main__':main()
