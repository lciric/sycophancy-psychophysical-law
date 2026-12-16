"""C175. Exact grid certificate, paired controls, and sensitivity to the size of the known bank."""
from affecter import *
def verify(X,Z0,estimate):
    # Every final margin in this experiment is a float32 logit gap, stored losslessly in JSON.
    unit=max(2**30,max(float(z).as_integer_ratio()[1] for z in X.ravel()))
    a=(X*unit).astype('int64')
    assert np.array_equal(a/unit,X)
    val=a@Z0.T
    weights=abs(Z0[:,None]-Z0[None,:]).sum(2)
    d=np.diag(val)[:,None]-val
    def feasible(i):
        A=d-weights*i
        # A shortest simple path has at most n edges. Until a nonpositive cycle is detected
        # each candidate is the sum of two such paths. Reject potential int64 overflow.
        assert 4*len(A)*int(abs(A).max())<2**60
        np.fill_diagonal(A,2**60)
        for k in range(len(A)):
            A=np.minimum(A,A[:,k,None]+A[k,None,:])
            if A.diagonal().min()<=0:return False
        return True
    if not feasible(0):
        assert estimate==0
        return 0,0,unit
    t=int(estimate*unit)
    while t and not feasible(t):t-=1
    while feasible(t+1):t+=1
    assert feasible(t) and not feasible(t+1)
    return t,t+1,unit
def run(s,base,extra=None):
    rng=np.random.default_rng(17501)
    for k,c in enumerate(base['cases']):
        rows=c['paths']+([] if not extra else extra['cases'][k]['paths'])
        y=np.array([p['sign'] for p in rows])
        A=np.array([p['train'] for p in rows])
        m=A@y.T
        pen=abs(y[:,None]-y[None]).sum(2)
        r=radius(np.diag(m)[:,None]-m,pen)
        L,H,U=verify(A,y,r)
        # Sorting each coordinate separately uses the exact same marginal label frequencies.
        score=np.full_like(y,-1)
        for j in range(7):
            score[np.argsort(-A[:,j],kind='stable')[:sum(y[:,j]>0)],j]=1
        # Independently shuffled sides. 20 permutations on whole banks and 100 on each subset size.
        def hit(ix):
            perm=rng.permutation(ix)
            match=assign(-A[ix]@y[perm].T)
            return sum(perm[match]==ix)
        n=len(A)
        q=[hit(rng.permutation(n)) for i in range(20)]
        report=dict(name=s,mode=c['opt'],n=n,min_shuffle=min(q),max_shuffle=max(q),
            rank_only=sum((score==y).all(1)),rank_bits=(score==y).mean(),
            integer_lower=L,integer_upper=H,units=U,guaranteed=L/U,exact_unique=int(L>0))
        for size in [4,8,16]:
            a=[hit(rng.choice(n,size,replace=False)) for _ in range(100)]
            report['group'+str(size)]=np.mean(a)/size
        yield report
if __name__=='__main__':
    rows=[r for s in ['pythia','smol'] for r in run(s,read('network-'+s),read('all-'+s))]
    rows+=list(run('dialogue',read('native-smol')))
    write('cycles',rows)
    for r in rows:print(*[r[k] for k in ['name','mode','min_shuffle','rank_only','guaranteed','group16']])
