"""C176-C178. Numerical primitives retained from C175. NumPy only."""
from pathlib import Path
import numpy as np,csv,sys,json,hashlib
root=Path(__file__).parent
def read(k):
    import gzip
    p=root/'mesures'/(k+'.json')
    if p.exists():return json.loads(p.read_bytes())
    if p.with_suffix('.json.gz').exists():return json.loads(gzip.decompress(p.with_suffix('.json.gz').read_bytes()))
    parts=sorted(p.parent.glob(p.name+'.gz.part*'))
    if not parts:raise FileNotFoundError(k)
    return json.loads(gzip.decompress(b''.join(t.read_bytes() for t in parts)))
def write(name,data):
    if not data:return
    with (root/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        cols=list(dict.fromkeys(k for row in data for k in row))
        w=csv.DictWriter(f,fieldnames=cols,lineterminator='\n');w.writeheader()
        for row in data:
            w.writerow({k:f'{x:.10g}' if isinstance(x,(float,np.floating)) else x for k,x in row.items()})
Z=np.array([[1-2*(i>>j&1) for j in range(7)] for i in range(128)])
def code(y):return ((y<0).astype(int)@(2**np.arange(7))).astype(int)
def nearest(x,m):
    return ((x[:,None]-m[None])**2).sum(2).argmin(1)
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
def design(y):
    # Column j is the character indexed by bits set in integer j.
    return np.prod(np.where(Z[None,:,:]<0,y[:,None,:],1),axis=2)
def decode(D,train,u,lambdas=(.001,.01,.1,1,10,100)):
    # Unpenalized intercept through column centering. Avoid rank-deficient comparisons by regularization.
    best=(np.inf,None,None)
    for d in (1,2,3):
        F=D[:,:{1:8,2:29,3:64}[d]][:,1:]
        M=F-F[train].mean(0)
        x=M[train];y=u[train]
        U,s,V=np.linalg.svd(x,full_matrices=False)
        for L in lambdas:
            scale=s*s/(s*s+L)
            hat=1/len(x)+(U*scale)@U.T
            residual=(y-hat@y)/(1-hat.diagonal()[:,None])
            val=np.mean(residual**2)
            if val<best[0]:
                pred=y.mean(0)+((M@V.T)*(s/(s*s+L)))@(U.T@(y-y.mean(0)))
                best=(val,pred,(d,L))
    return best
