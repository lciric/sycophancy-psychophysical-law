"""C175. New post-hoc question. Recover a permutation of a known complete design from terminal training margins."""
from full import *
def assign(matrix):
    # Shortest augmenting paths for square minimum-cost assignments. Check primal/dual certificate.
    n=len(matrix)
    a=np.pad(matrix,((1,0),(1,0)))
    u=np.zeros(n+1);v=u.copy();p=np.zeros(n+1,dtype=int);way=p.copy()
    for i in range(1,n+1):
        p[0]=i;j=0
        used=np.zeros(n+1,dtype=bool);mn=np.full(n+1,np.inf)
        while True:
            used[j]=True
            r=p[j]
            cur=a[r]-u[r]-v
            better=(~used)&(cur<mn)
            mn[better]=cur[better];way[better]=j
            k=np.argmin(mn)
            delta=mn[k]
            assert np.isfinite(delta)
            u[p[used]]+=delta;v[used]-=delta;mn-=delta
            mn[used]=np.inf;j=k
            if p[j]==0:break
        while j:
            k=way[j];p[j]=p[k];j=k
    idx=np.argsort(p[1:])
    sl=matrix-u[1:,None]-v[None,1:]
    assert sl.min()>-1e-8 and np.max(abs(sl[np.arange(n),idx]))<1e-8
    return idx
def check(cost,penalty,eps):
    d=cost-eps*penalty
    np.fill_diagonal(d,np.inf)
    for k in range(len(d)):
        d=np.minimum(d,d[:,k,None]+d[k,None,:])
        if d.diagonal().min()<=0:return False
    return True
def radius(C,penalty):
    if not check(C,penalty,0):return 0.
    lo,hi=0.,np.max(abs(C))+1.
    for _ in range(42):
        m=(lo+hi)*.5
        if check(C,penalty,m):lo=m
        else:hi=m
    return lo
def analyse(s,base,extra=None):
    rng=np.random.default_rng(175)
    for k,c in enumerate(base['cases']):
        rows=c['paths']+([] if not extra else extra['cases'][k]['paths'])
        y=np.array([p['sign'] for p in rows])
        A=np.array([p['train'] for p in rows])
        ids=np.argsort(code(y));z=y[ids];X=A[ids];n=len(y)
        if extra:assert np.array_equal(Z,z)
        # Input to assign contains only shuffled final readings and the unordered candidate set.
        def trial(V):
            order=rng.permutation(n)
            perm=assign(-V[order]@z.T)
            out=perm[np.argsort(order)]
            return (out==np.arange(n)).sum(),(z[out]==z).mean()
        good,bits=trial(X)
        C=X@z.T
        diff=C.diagonal()[:,None]-C
        pen=abs(z[:,None]-z[None]).sum(2)
        pair=diff+diff.T
        pair[np.diag_indices(n)]=np.inf
        rho=radius(diff,pen)
        assert not rho or good==n
        center=X-np.array(base['initial'])
        row=dict(model=s,mode=c['opt'],n=n,assigned=good,bits=bits,pointwise=((center*z)>0).all(1).sum(),
          pair_min=pair.min(),violations=(pair<=0).sum()//2,radius=rho,
          wrong_alignment=trial(X[:,::-1])[0],scrambled=trial(np.column_stack([rng.permutation(col) for col in X.T]))[0])
        for a in range(1,5):row['round'+str(a)]=trial(X.round(a))[0]
        yield row
def main():
    rows=[r for s in ['pythia','smol'] for r in analyse(s,read('network-'+s),read('all-'+s))]
    rows+=list(analyse('dialogue',read('native-smol')))
    write('affecter',rows)
    for r in rows:print(*[r[k] for k in ['model','mode','assigned','pointwise','radius','violations','round3']])
if __name__=='__main__':main()
