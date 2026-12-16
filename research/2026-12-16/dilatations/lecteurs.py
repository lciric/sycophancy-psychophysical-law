"""Known columns, unknown row matching. Each scorer sees only the bank under test."""
from mesures import *
import numpy as np
from scipy.special import ndtri,logit
from scipy.optimize import linear_sum_assignment
def power(A,a):
    e,U=np.linalg.eigh(A)
    assert min(e)>1e-12
    return (U*(e**a))@U.T
def roots(X,reg):
    V=X.T@X/len(X)
    return V+reg*np.trace(V)/len(V)*np.eye(len(V))
def design(X,Y,reg):
    V=roots(X,reg);C=roots(Y,reg)
    if min(np.linalg.eigvalsh(V))<1e-11:V=V+1e-8*np.eye(len(V))
    s=power(C,.5);h=power(V,-.5)
    T=s@power(s@V@s,-.5)@s
    assert np.max(abs(T@V@T-C))<1.e-6
    return dict(transport=T,white=h,both=h@power(C,-.5))
def mid(A):
    return ((A[:,None]<A[None,:]).sum(0)+.5*(A[:,None]==A[None,:]).sum(0))/len(A)
def inputs(X):
    yield 'raw',X
    yield 'binary',np.sign(X)
    for tag in ['column','pooled','absolute']:
        q=mid(X) if tag=='column' else mid((abs(X) if tag=='absolute' else X).reshape(-1,1)).reshape(X.shape)
        if tag=='absolute':q=.5+.5*q*np.sign(X)
        for k,f in [('uniform',lambda u:2*u-1),('normal',ndtri),('logistic',logit)]:
            yield tag+'_'+k,f(q)
def predictors(X,Y):
    V=Y-Y.mean(0)
    for tag,U in inputs(X):
        A=U-U.mean(0)
        yield tag+'-direct',A@V.T
        if tag not in ['raw','column_uniform','column_normal','column_logistic']:continue
        for reg in (0.,.01):
            for k,t in design(A,V,reg).items():
                yield tag+'-'+k+('01' if reg else ''),A@t@V.T
def check(M,target,Y):
    n=len(M)
    # Resolution fixed relative to maximum absolute entry. Use integer assignment scores.
    d=max(1e-20,abs(M).max())
    C=np.rint(M/d*10**9).astype('int64')
    z=linear_sum_assignment(-C)[1]
    row=np.arange(n)
    G=C[row,target,None]-C
    W=G[:,target]
    gap=int(G[row,z].sum())
    assert gap<=0
    if gap<0:state='beaten'
    else:
        P=W*n-(1-np.eye(n,dtype='int64'))
        state='tie' if P[row,linear_sum_assignment(P)[1]].sum()<0 else 'strict'
    return dict(hits=int((target==z).sum()),state=state,bits=int((Y[target]!=Y[z]).sum()),loss=-gap,aligned=pack(z))
def real(X,Y,seed,noise=False):
    rng=np.random.default_rng(seed)
    n=len(Y);a,b=rng.permutation(n),rng.permutation(n)
    U=X[a];T=Y[b]
    if noise:U=np.column_stack([rng.permutation(v) for v in U.T])
    target=np.argsort(b)[a]
    return U,T,target
def score_case(X,Y,seed,noise=False):
    U,T,target=real(X,Y,seed,noise)
    H=[]
    for tag,M in predictors(U,T):
        r=check(M,target,T)
        H.append(dict(reader=tag,**r))
    return H
def fixtures():
    Y=np.array(list(itertools.product([-1,1],repeat=3)))
    K=np.array([[5,2,1],[2,4,0],[1,0,1.5]])
    X=Y@K
    assert np.allclose(X@design(X,Y,0.)['transport'],Y)
    Q0=[r for r in score_case(X[:,::-1],Y,71) if r['reader']=='raw-transport'][0]
    assert Q0['hits']<len(Y)
    assert np.array_equal(mid(X),mid(X**3))
def main():
    fixtures()
    H=[];J=[]
    for ix,(key,X,Y) in enumerate(samples((36,24))):
        x,z=np.array(X),np.array(Y);N=len(x)
        seed=20301+ix*701
        U,V,t=real(x,z,seed)
        J.append(dict(bank=key,seed=seed,correct=pack(t)))
        D=score_case(x,z,seed)
        for r in D:H.append(dict(bank=key,**r))
        if N==36:
            v=[str(r['hits'])+r['state'][0] for r in D if r['reader'] in ['raw-direct','column_normal-direct',
                  'column_normal-transport','column_normal-white','column_normal-both','column_uniform-transport']]
            print(key,*v)
    write('individus',H);write('permuter',J)
    for group in [36,24]:
        Z=defaultdict(list)
        for r in H:
            if r['bank'].endswith(str(group)):Z[r['reader']].append(r)
        B=[(sum(r['state']=='strict' for r in L),sum(r['hits'] for r in L),sum(r['bits'] for r in L),k) for k,L in Z.items()]
        print(group,sorted(B,reverse=True)[:6])
if __name__=='__main__':main()
