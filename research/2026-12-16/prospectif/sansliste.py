"""C185. No catalogue of policies. Only m x p final margins with oriented columns."""
from reconstruction import *
def extensions(M):
    n,p=M.shape
    A=np.c_[np.ones(n),M-M.mean(0)]
    U,s,V=np.linalg.svd(A,full_matrices=False)
    rank=int((s>s[0]*1.e-12).sum())
    U=U[:,:rank];D=U.copy();piv=[]
    for j in range(rank):
        i=int(np.argmax(np.linalg.norm(D,axis=1)))
        v=D[i]/np.linalg.norm(D[i])
        D-=np.outer(D@v,v)
        piv.append(i)
    choices=factorial(rank)[::2]
    assert np.all(choices[:,0]==1)
    E=U@np.linalg.solve(U[piv],choices.T)
    return U,E,rank
def exact_count(M):
    _,E,_=extensions(M)
    return int(np.sum(np.max(abs(abs(E)-1),0)<1.e-7))-1
def recover(M):
    n,p=M.shape;U,E,rank=extensions(M)
    Q=U@U.T;C=M-M.mean(0)
    Z=np.where(E>=0,1,-1)
    for it in range(20):
        F=np.where(Q@Z>=0,1,-1)
        if np.array_equal(Z,F):break
        Z=F
    def choose(Z0):
        Z=np.unique((Z0*Z0[0:1]).T,axis=0).T
        Z=Z[:,Z.min(0)<0]
        if not Z.size:return []
        scores=np.linalg.norm(Z-Q@Z,axis=0)/np.linalg.norm(Z-Z.mean(0),axis=0)
        return [(scores[i],Z[:,i]) for i in np.argsort(scores,kind='stable')]
    basis=np.ones((n,1));errs=[];extras=0
    for level,Z1 in enumerate([Z,np.where(C>=0,1,-1),1-2*np.eye(n,dtype=int)]):
        for loss,v in choose(Z1):
            if len(errs)==p:break
            W=np.c_[basis,v]
            if np.linalg.matrix_rank(W)==W.shape[1]:
                basis=W;errs.append(loss);extras+=int(level>0)
    assert len(errs)==p
    B=np.linalg.lstsq(basis,C,rcond=None)[0][1:]
    ix=assign(-abs(B));j=np.arange(p)
    raw=basis[:,1:];Y=np.zeros((n,p),int)
    Y[:,ix]=raw*np.where(B[j,ix]>=0,1,-1)
    return Y,dict(rank=rank,defect=max(errs),fallback=extras,iterations=it+1,trace=abs(B[j,ix]).sum())
def control():
    # False: a full-rank set with only p+1 rows gives every sign vector in its column space.
    Z=1-2*np.eye(3,dtype=int)
    a=np.vstack((np.ones(3,int),Z))
    assert exact_count(a)>3
    rng=np.random.default_rng(413)
    Y=factorial(9)[rng.permutation(512)[:36]]
    B=rng.normal(size=(9,9));M=Y@(B.T@B+np.eye(9))+rng.normal(size=9)
    assert exact_count(Y)==9 and np.array_equal(recover(M)[0],Y)
    print('Extra sign rejected and affine witness verified')
def evaluate(M,Y,rng,key):
    n,p=M.shape;idx=rng.permutation(n);G=M[idx]
    # No truth-dependent transformations in the decoders.
    B,diag=recover(G)
    A=np.where(G>=G.mean(0),1,-1)
    R=-np.ones((n,p),int)
    for j in range(p):R[np.argsort(-G[:,j],kind='stable')[:n//2],j]=1
    control=np.column_stack([rng.permutation(z) for z in G.T])
    P=recover(control)[0]
    for name,V in [('space',B),('center',A),('rank',R),('placebo',P)]:
        T=Y[idx]
        pairs=abs((V.T@T)/n)
        align=assign(-pairs)
        ok=np.all(V==T,axis=1)
        yield dict(**key,n=n,rule=name,exact=sum(ok),bits=(V==T).mean(),columns=np.all(V==T,0).sum(),
           equivalent=sum(pairs[np.arange(p),align]==1),best_bits=(1+pairs[np.arange(p),align].mean())/2,
           support_exact_directions=exact_count(Y),distinct=len(np.unique(V,axis=0)),**(diag if name=='space' else {}))
def main(partial=False):
    control();out=[]
    for s in ['smol','pythia','third']:
        try:f=read('new-'+s)
        except FileNotFoundError:
            if partial:continue
            raise
        for c in f['cases']:
            if c['n']!=9:continue
            key=dict(model=s,mode=c['mode'],seed=c['seed'])
            rng=np.random.default_rng(185+c['seed'])
            Y=np.array([p['sign'] for p in c['paths']])
            X=np.array([p['train']['m'] for p in c['paths']])
            for n in sorted(set([24,len(X)]),reverse=True):out.extend(evaluate(X[:n],Y[:n],rng,key))
    write('sans_liste',out)
    print([(a['model'],a['mode'],a['seed'],a['exact'],a['equivalent']) for a in out if a['n']==36 and a['rule']=='space'])
if __name__=='__main__':main('--partial' in sys.argv)
