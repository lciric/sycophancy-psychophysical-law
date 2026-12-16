"""C199. Equal-start quadratic matching. Only the anonymous margins and the supplied catalogue enter find()."""
from pathlib import Path
import sys
ROOT199=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT199.parent/'catalogues'))
from essai import *
from scipy.spatial.distance import cdist

ARMS=('seven','spread','six','full')
def projections(X):
    n=len(X)
    U,s,V=np.linalg.svd(X-X.mean(axis=0),full_matrices=False)
    r=int(sum(s>s[0]*max(X.shape)*np.finfo(float).eps))
    def P(d):
        Z=U[:,:min(r,d)]
        return Z@Z.T
    six=P(6);seven=P(7);full=P(16)
    return dict(seven=seven+1/n,spread=.9*six+.1*full+1/n,six=six+1/n,full=full+1/n),r

def matrix_change(T):
    d=np.diagonal(T,axis1=-2,axis2=-1)
    return d[...,None]+d[...,None,:]-2*T

def improve_all(A,B,perms):
    # All entries are integers, including in the double precision arrays.
    n=len(A)
    assert max(np.max(abs(A)),np.max(abs(B)))<=100000 and n<=36
    assert np.array_equal(A,np.rint(A)) and np.array_equal(B,np.rint(B))
    done=perms.copy();active=np.arange(len(done))
    depth=np.zeros(len(done),int)
    H=matrix_change(A)
    while len(active):
        R=done[active]
        T=B[R[:,:,None],R[:,None,:]]
        M=A@T
        d=np.diagonal(M,axis1=1,axis2=2)
        D=H*matrix_change(T)-2*(d[:,:,None]+d[:,None,:]-M-M.transpose(0,2,1))
        z=D.reshape(len(R),-1)
        pair=z.argmax(axis=1)
        more=z[np.arange(len(z)),pair]>0
        active=active[more]
        i,j=np.divmod(pair[more],n)
        done[active,i],done[active,j]=done[active,j],done[active,i]
        depth[active]+=1
        assert depth.max()<2000
    return done,depth

def features(M):
    n=len(M)
    rem=np.array([np.delete(np.arange(n),i) for i in range(n)])
    T=M[rem[:,:,None],rem[:,None,:]]
    diag=np.diagonal(T,axis1=1,axis2=2)[:,:,None]
    edges=np.sort(T[:,~np.eye(n-1,dtype=bool)].reshape(n,n-1,n-2),axis=2)
    extra=M[rem,np.arange(n)[:,None]][:,:,None]
    return rem,np.concatenate((diag,edges,extra,extra),axis=2)

def pivots(A,B,first):
    n=len(A)
    pre=np.empty((3*n+1,n),dtype=int)
    pre[0]=first
    ra,fa=features(A)
    rb,fb=features(B)
    for k,i in enumerate(np.argsort(A.diagonal(),kind='stable')[[0,n//2,n-1]]):
        for j in range(n):
            t=pre[1+k*n+j]
            t[i]=j
            t[ra[i]]=rb[j,linear_sum_assignment(cdist(fa[i],fb[j],'sqeuclidean'))[1]]
    assert np.all(np.sort(pre,axis=1)==np.arange(n))
    return pre

def objective(A,B,T):
    return np.sum((A-B[T[:,:,None],T[:,None,:]])**2,axis=(1,2))
def fixed(M):
    return np.rint(M*100000)
def find(M,Q):
    # Mirrors C196, including the polished profile initialization, before pivot restarts.
    v=linear_sum_assignment(distances(signatures(M),signatures(Q)))[1]
    first,_=polish(M,Q,v)
    A=fixed(M);B=fixed(Q)
    init=pivots(A,B,first)
    P,steps=improve_all(A,B,init)
    score=objective(A,B,P)
    pick=score.argmin()
    best=P[pick]
    return best,dict(starts=len(P),swaps=int(steps.sum()),distinct=len(np.unique(P,axis=0)),
                     best_cost=int(score[pick]),ties=int(np.sum(score==score[pick])),
                     winners=len(np.unique(P[score==score[pick]],axis=0)),start=int(pick),initial=int(score[0]))

def controls199():
    G=cube(7)
    A=project(G,7)[0]
    assert np.max(abs(A-A[np.arange(128)^1][:,np.arange(128)^1]))<1e-10
    rng=np.random.default_rng(199)
    for n in (24,36):
        Z=G[rng.permutation(128)[:n]]
        b=rng.permutation(n)
        U=Z[b]@rng.normal(size=(7,16))+rng.normal(size=16)
        Q=project(Z,7)[0]
        M,r=projections(U)
        assert r==7
        assert np.allclose(M['full'],M['seven'])
        assert np.array_equal(find(M['seven'],Q)[0],b)
        assert np.allclose(projections(np.ones_like(U))[0]['spread'],1/n)
        H=rng.normal(size=U.shape)
        for tag,S in projections(H)[0].items():
            v=linear_sum_assignment(distances(signatures(S),signatures(Q)))[1]
            first=polish(S,Q,v)[0]
            p=solve(fixed(S).astype('int64'),fixed(Q).astype('int64'),first)
            assert np.array_equal(find(S,Q)[0],p)
    print('Symmetry, rank and scalar pivot controls passed',flush=True)

def data199():
    verified()
    H={k:v for v,k in [line.split('  ',1) for line in (ROOT/'SHA256SUMS').read_text('utf8').splitlines()]}
    for f in ('essai.py','indices.csv','essai.csv'):
        assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==H[f]
    order=[z for z in csv.DictReader((ROOT/'indices.csv').open(encoding='utf8')) if z['objective']=='whitened']
    idx=0
    for key,U,Z,C,truth,h0 in grids():
        F,i,j=alter(Z,key['n'],key['subset'])
        for label,X,Y in [('intact',U,Z),('scrambled',C,Z),('bit',U,F)]:
            row=order[idx]
            idx+=1
            assert row['kind']==label and all(str(v)==row[k] for k,v in key.items())
            old=np.fromstring(row['permutation'],sep=' ',dtype=int)
            yield dict(**key,kind=label),X,Y,truth,Z[truth],old
    assert idx==576
def run(out):
    controls199()
    rows=[]
    for i,(key,X,Y,t,target,old) in enumerate(data199()):
        M,r=projections(X)
        assert r==16
        Q=project(Y,7)[0]
        for tag in ARMS:
            if tag=='seven':
                # The full reference was already fitted twice in C198.
                if i%48:continue
                b,a=find(M[tag],Q)
                assert np.array_equal(b,old)
                continue
            b,a=find(M[tag],Q)
            rows.append(dict(**key,arm=tag,**a,perm=' '.join(map(str,b))))
        if (i+1)%24==0:print('inputs',i+1,flush=True)
    assert len(rows)==1728
    write('recherche',rows,out)

def replay199(f,files):
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            f(Path(td))
            for k in files:assert (Path(td)/(k+'.csv')).read_bytes()==(ROOT199/(k+'.csv')).read_bytes(),k
    else:f(ROOT199)
if __name__=='__main__':replay199(run,['recherche'])
