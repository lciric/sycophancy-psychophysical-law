"""C196. Diagnostic swaps and capped exact checks for integer-valued projector arrays."""
from opaque import *
from opaque import data
def rounded(M,p):
    A=project(M,p)[0]
    return np.rint(A*100000).astype('int64')
def off(M):
    return np.sort(M[~np.eye(len(M),dtype=bool)].reshape(len(M),len(M)-1),axis=1)
def lower_forced(C):
    n=len(C)
    assert C.min()>=0 and int(C.max())*10*n**2<2**62
    r=linear_sum_assignment(C)[1]
    K=C[:,r];d=K.diagonal()
    # Directed edge i -> j uses j's currently matched column for row i.
    D=K-d[:,None];L=D.copy()
    for i in range(n):L=np.minimum(L,L[:,i,None]+L[i,None,:])
    assert np.all(L.diagonal()==0)
    # A cycle forced to use i -> j can return on a shortest path.
    return (d.sum()+D+L.T)[:,np.argsort(r)]
def val(A,B,t):
    return int(np.sum((A-B[t][:,t])**2))
def gains(A,B):
    C=A@B
    return change(A)*change(B)-2*(C.diagonal()[:,None]+C.diagonal()[None,:]-C-C.T)
def search(A,B,guess,budget):
    n=len(A)
    assert n<=36 and max(abs(A).max(),abs(B).max())<=100000
    assert np.array_equal(A,A.T) and np.array_equal(B,B.T) and sorted(guess)==list(range(n))
    cap=val(A,B,guess)
    alt=None;used=0;stop=False
    def tree(I,J):
        nonlocal used,stop,alt
        if used>=budget:stop=True;return
        used+=1
        if len(I)==n:
            t=J[np.argsort(I)]
            if not np.array_equal(t,guess) and val(A,B,t)<=cap:alt=t.copy()
            return
        a=np.setdiff1d(np.arange(n),I,assume_unique=True)
        b=np.setdiff1d(np.arange(n),J,assume_unique=True)
        spent=int(np.sum((A[I][:,I]-B[J][:,J])**2))
        if spent>cap:return
        U,V=A[a][:,a],B[b][:,b]
        C=2*distances(A[a][:,I],B[b][:,J])
        C+=(U.diagonal()[:,None]-V.diagonal()[None,:])**2
        C+=distances(off(U),off(V))
        if spent+C.min(axis=1).sum()>cap:return
        lb=spent+lower_forced(C)
        allow=lb<=cap
        n0=allow.sum(axis=1)
        if n0.min()==0:return
        if n0.min()==1:
            forced=np.flatnonzero(n0==1)
            cols=np.argmax(allow[forced],axis=1)
            if len(set(cols))<len(cols):return
            tree(np.r_[I,a[forced]],np.r_[J,b[cols]])
            return
        # Branch on the row with fewest remaining edges, then largest
        # gap between the two best lower bounds.
        gaps=np.diff(np.sort(lb,axis=1)[:,:2],axis=1)[:,0]
        u=np.lexsort((-gaps,n0))[0]
        for j in np.argsort(lb[u],kind='stable'):
            if not allow[u,j]:break
            tree(np.append(I,a[u]),np.append(J,b[j]))
            if stop or alt is not None:return
    tree(np.array([],dtype=int),np.array([],dtype=int))
    if alt is not None:
        cost=val(A,B,alt)
        return 'better' if cost<cap else 'competitor',used,cost
    return 'unknown' if stop else 'unique',used,None
def control():
    from itertools import permutations
    A=np.eye(5,dtype='int64')
    assert search(A,A,np.arange(5),500)[0]=='competitor'
    rng=np.random.default_rng(196)
    P=list(map(np.array,permutations(range(6))))
    for j in range(12):
        T=rng.integers(0,200,(6,6))
        C=lower_forced(T)
        gold=np.full_like(T,10**9)
        for t in P:
            v=T[np.arange(6),t].sum()
            gold[np.arange(6),t]=np.minimum(gold[np.arange(6),t],v)
        assert np.array_equal(C,gold)
        B=rng.integers(-20,21,(6,6));A=T+T.T;B=B+B.T
        v=[val(A,B,t) for t in P]
        for k in (int(np.argmin(v)),0):
            label,used,res=search(A,B,P[k],20000)
            assert label!='unknown' and (label=='unique')==(v[k]<min(v[:k]+v[k+1:]))
    print('Exact checks passed')
def main(out):
    control()
    result=[];rng=np.random.default_rng(19642)
    for model,mode,seed,n,k,chosen,key,X,Y in data():
        # Mirror the full order of RNG draws in opaque.probe(), including the null.
        a=rng.permutation(n);b=rng.permutation(n)
        U=X[a][:,rng.permutation(X.shape[1])]*rng.choice([-1,1],X.shape[1])
        Z=Y[b]
        R=estimate(U,Z)[0]['profile_swap']
        for x in U.T:rng.permutation(x)
        t=np.argsort(b)[a];p=Y.shape[1]
        A=rounded(U,p);B=rounded(Z,p)
        gain=gains(A,B[t][:,t])
        f,g=np.unravel_index(gain.argmax(),gain.shape)
        test=t.copy();test[f],test[g]=test[g],test[f]
        assert val(A,B,t)-val(A,B,test)==2*gain.max()
        state='skip';steps=0;cost=None
        if key=='train9' and (mode=='sgd' or (mode=='adam' and n==24)):
            state,steps,cost=search(A,B,R,1500)
        result.append(dict(model=model,mode=mode,seed=seed,n=n,subset=k,selected=chosen,source=key,
                           hits=int(sum(R==t)),truth_cost=val(A,B,t),decoded_cost=val(A,B,R),
                           improving_pairs=int((gain>0).sum()//2),max_gain=int(2*gain.max()),
                           row1=int(a[f]),row2=int(a[g]),verification=state,nodes=steps,alternative_cost=cost))
        if state!='skip':print(model,mode,seed,n,result[-1]['hits'],state,steps,flush=True)
    write('controle',result,out)
if __name__=='__main__':
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            main(Path(td))
            assert (Path(td)/'controle.csv').read_bytes()==(HERE/'controle.csv').read_bytes()
    else:main(HERE)
