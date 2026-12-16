"""C196. Post hoc second search. No metadata or ground truth passed to solve()."""
from controle import *
def solve(A,B,start):
    n=len(A)
    best=start.copy()
    # All entries are rounded before scoring. The ascent condition is exact on this grid.
    def improve(r):
        r=r.copy()
        while True:
            d=gains(A,B[r][:,r]);i,j=np.unravel_index(d.argmax(),d.shape)
            if d[i,j]<=0:return r
            r[i],r[j]=r[j],r[i]
    best=improve(best)
    bestval=val(A,B,best)
    def split(M,k):
        rem=np.flatnonzero(np.arange(n)!=k)
        U=M[rem][:,rem]
        return rem,np.column_stack((U.diagonal(),off(U),M[rem,k],M[rem,k]))
    items=[split(B,j) for j in range(n)]
    for i in np.argsort(A.diagonal(),kind='stable')[[0,n//2,n-1]]:
        ai,af=split(A,i)
        for j,(bj,bf) in enumerate(items):
            g=np.empty(n,dtype=int);g[i]=j
            g[ai]=bj[linear_sum_assignment(distances(af,bf))[1]]
            z=improve(g)
            cost=val(A,B,z)
            if cost<bestval:bestval=cost;best=z
    return best
def main(out):
    rng=np.random.default_rng(19642)
    prior=list(csv.DictReader((HERE/'controle.csv').open(encoding='utf8')))
    outrows=[]
    for row,(model,mode,seed,n,k,chosen,key,X,Y) in zip(prior,data(),strict=True):
        a=rng.permutation(n);b=rng.permutation(n)
        U=X[a][:,rng.permutation(X.shape[1])]*rng.choice([-1,1],X.shape[1])
        Z=Y[b];C=np.column_stack([rng.permutation(x) for x in U.T])
        if key!='train9' and not chosen:continue
        p=Y.shape[1];B=rounded(Z,p);t=np.argsort(b)[a]
        rec=dict(model=model,mode=mode,seed=seed,n=n,subset=k,source=key,starts=3*n+1)
        for prefix,F in [('',U),('null_',C)]:
            v=estimate(F,Z)[0]['profile_swap']
            A=rounded(F,p)
            r=solve(A,B,v)
            rec[prefix+'initial']=int(sum(v==t))
            rec[prefix+'hits']=int(sum(r==t))
            if prefix:continue
            assert int(row['hits'])==sum(v==t) and int(row['decoded_cost'])==val(A,B,v)
            rec['initial_cost']=val(A,B,v);rec['final_cost']=val(A,B,r)
            assert rec['final_cost']<=rec['initial_cost']
            state=row['verification'];steps=0
            if state!='skip' and not np.array_equal(v,r):
                state,steps,_=search(A,B,r,1500)
            rec['verification']=state;rec['extra_nodes']=steps
        outrows.append(rec)
        print(model,mode,key,n,rec['initial'],rec['hits'],state,rec['null_hits'],flush=True)
    write('pivots',outrows,out)
if __name__=='__main__':
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            main(Path(td))
            assert (Path(td)/'pivots.csv').read_bytes()==(HERE/'pivots.csv').read_bytes()
    else:main(HERE)
