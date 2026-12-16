"""C200. Shared sources, affine tests and exact integer witnesses."""
import sys,itertools,hashlib,csv,math,tempfile
from pathlib import Path
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parent/'rangs'))
from lecture import np,linprog,dyadic,read,cube,write,dot
from degre import annihilate
from scipy.linalg import qr

bits=tuple(range(7))
pairs=tuple(itertools.combinations(bits,2))
def banks():
    for model in ('smol','pythia'):
        src=read(model)
        for z in src['cases']:
            if z['n']!=7:continue
            R=z['paths']
            Y=np.array([p['sign'] for p in R])
            assert np.array_equal(Y,cube(7))
            A,T,P,D=[np.array([p[k][u] for p in R]) for k,u in [('test','m'),('train','m'),('test','p'),('test','t')]]
            assert T.shape==(128,7) and A.shape==P.shape==D.shape==(128,16)
            assert all(p['batches']==[list(bits)]*4 for p in R)
            yield dict(model=model,mode=z['mode']),Y,A,T,P,D
def fields(S,k):
    return [v for j in range(1,min(k,len(S))+1) for v in itertools.combinations(sorted(S),j)]
def augmented(A,Y,S,k):
    return np.column_stack([A]+[Y[:,v].prod(axis=1) for v in fields(S,k)])
def digits(V):return ''.join(map(str,sorted(V))) or '-'
def packed(v):return ' '.join(map(str,v))
def witness(A,y):
    # Floating point only proposes a witness. Final decisions use integer equalities or strict margins.
    assert sorted(set(y))==[-1,1]
    F=dyadic(A)
    Z=np.c_[np.ones(len(A)),A]
    n,d=Z.shape
    Q,R,p=qr(Z,pivoting=True,mode='economic')
    rank=int(np.linalg.matrix_rank(Z))
    H=Q[:,:rank]*y[:,None]
    C=[[int(a)*u for u in row] for row,a in zip(F,y)]
    result=linprog(np.zeros(rank),A_ub=-H,b_ub=-np.ones(n),bounds=(None,None),method='highs')
    if result.success:
        v=np.zeros(d);v[p[:rank]]=np.linalg.solve(R[:rank,:rank],result.x)
        for factor in (10**6,10**10,10**14):
            w=[round(float(t)*factor) for t in v]
            if min(dot(x,w) for x in C)>0:return dict(ok=1,ids='',w=packed(w))
    E=np.vstack([H.T,np.ones(n)])
    rng=np.random.default_rng(200)
    for it in range(6):
        dual=linprog(rng.random(n),A_eq=E,b_eq=np.r_[np.zeros(rank),1.],bounds=(0,None),method='highs')
        if not dual.success:continue
        for tol in (1.e-10,0.,1.e-7):
            ix=np.flatnonzero(dual.x>tol)
            if not len(ix):continue
            M=np.array([C[i] for i in ix],dtype=object)
            w=annihilate(M.T)
            if w is not None and min(w)>0 and max(abs(np.array(w,dtype=object)@M))==0:
                return dict(ok=0,ids=packed(ix),w=packed(w))
    raise RuntimeError(('uncertified',n,d,rank))
def controls():
    X=np.array([[-1,-1],[-1,1],[1,-1],[1,1]],float)
    assert not witness(X,X.prod(axis=1))['ok']
    assert not witness(X*0,X[:,0])['ok']
    assert witness(X,X[:,0])['ok']
    assert witness(np.c_[X,X],X[:,1])['ok']
    assert witness(np.eye(4),X.prod(axis=1))['ok']
def run(job,tables):
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)
            job(out)
            for name in tables:
                f=name+'.csv'
                assert (BASE/f).read_bytes()==(out/f).read_bytes(),f
    else:job(BASE)
