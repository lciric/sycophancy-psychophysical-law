"""Audit witnesses for transitivity and sharp information at fixed budgets."""
from universel import *
from math import factorial as fac
def coefficients(n,p,a,b):
    v=[0]*(1<<n)
    blocks=rest(p,a,b)
    for k in range(len(blocks)+1):
        for s in itertools.combinations(blocks,k):
            for i,sign in ((a,1),(b,-1)):
                v[sum(s)+(1<<i)]=Q(sign,(len(blocks)+1)*math.comb(len(blocks),k))
    return v
def shapley(y,n):
    # Compute individual contributions separately to verify the contrast.
    z=[]
    for j in range(n):
        t=Q(0)
        for i in range(1<<n):
            if i>>j&1:continue
            k=i.bit_count()
            t+=Q((y[i|1<<j]-y[i])*fac(k)*fac(n-1-k),fac(n))
        z.append(t)
    return z
def binary():
    for r in read('petits'):
        n=int(r['n'])
        p=[sum(1<<int(b) for b in a) for a in r['groups'].split()]
        assert sum(p)==2**n-1 and sum(a.bit_count() for a in p)==n
        y=list(map(int,r['table']))
        if int(r['monotone']):assert all(y[s]<=y[s|1<<j] for j in range(n) for s in range(1<<n))
        g=[exchange(y,p,a,b) for a,b in [(0,1),(1,2),(2,0)]]
        assert min(g)>0 and g==list(map(Q,r['edges'].split()))
    # With n=4 the only possible context schemes are coarse and fine.
    # Record all possible joint signs in arbitrary pair comparisons.
    for d,e,h,j in itertools.product([-1,0,1],repeat=4):
        coarse=d+e;fine=2*(d+e)+h+j
        assert coarse*fine>=0 and (not coarse or not fine or coarse*fine>0)
def theorem():
    n=7;E=list(itertools.combinations(range(n),2));J=list(range(128))
    full=tuple(1<<j for j in range(n));coarse=(127,)
    X=[coefficients(n,full,a,b) for a,b in E]
    Z=[coefficients(n,coarse,a,b) for a,b in E]
    volume=[sum(abs(v[i]) for v in X) for i in J]
    assert all(v==(Q(n,comb(n,i.bit_count())) if i not in (0,127) else 0) for i,v in enumerate(volume))
    R=[]
    for label,idx in [('seven',set(full)),('eight',set(full)|{127}),
                      ('both',set(full)|{127^v for v in full}),('all',set(J)-{0,127})]:
        radii=[sum(abs(v[i]) for i in J if i not in idx)/2 for v in X]
        assert max(radii)=={'seven':Q(5,6),'eight':Q(5,6),'both':Q(2,3),'all':0}[label]
        R.append(dict(design=label,n=len(idx),radius=str(max(radii)),volume=str(sum(volume[i] for i in idx))))
    # The target is an array of all 21 differences. The center at both ends is exactly one third the normalized score.
    for x,z in zip(X,Z):
        assert all((Q(c,3) if c else 0)==(a if c else 0) for a,c in zip(x,z))
        assert sum(abs(a-c) for a,c in zip(x,z))==Q(8,3)
    write('cout',R)
    # Verify all 877 fixed partitions by constructing blocked contexts at each size or checking the endpoints.
    H=[]
    for p in parts(tuple(range(n))):
        accessible=set();blocks=set();lost=set()
        for a,b in E:
            d=rest(p,a,b);blocks.add(len(d))
            L={sum(s) for j in range(len(d)+1) for s in itertools.combinations(d,j)}
            for s in L:accessible.update((s|1<<a,s|1<<b))
            lost.update(s.bit_count() for s in J if not s&(1<<a|1<<b) and s not in L)
        if len(p)<n:assert lost=={1,2,3,4}
        else:assert not lost
        if len(p) in (1,n):
            x=0
        else:
            m=max(blocks)
            # extremal response table, one for each permitted response convention
            x=2-4*Q(1,m+1)
            a,b=next((i,j) for i,j in E if len(rest(p,i,j))==m)
            u=coefficients(n,p,a,b);v=coefficients(n,coarse,a,b)
            y=[int(t>r) for t,r in zip(u,v)]
            assert exchange(y,p,a,b)-exchange(y,coarse,a,b)==x
        H.append(dict(blocks=len(p),groups=' '.join(map(str,p)),needed=len(accessible),max_context_blocks=max(blocks),normalized_cost=str(x)))
    write('prix',H)
    for n in range(3,8):
        y=[(a*11+a*a*19)%23 for a in range(1<<n)]
        p=shapley(y,n)
        for i,j in itertools.combinations(range(n),2):
            assert (p[i]-p[j])==exchange(y,tuple(1<<r for r in range(n)),i,j)
def main():
    binary();theorem();print('coherent design and all grouping costs verified')
if __name__=='__main__':main()
