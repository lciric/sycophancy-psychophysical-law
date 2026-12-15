"""C124. Project, fit and save the sufficient products, no new model calls."""
from trial import *
from pathlib import Path
import sys
U=index().reshape(-1,4)[:,:2].ravel()
C=np.array([i*18+j for i in range(64) for j in (0,3,4,5,6,7,8)])
assert len(U)==128 and len(C)==448 and len(set(U)|set(C))==576
def fit(K):
    yy=np.column_stack(list(labels().values())).reshape(64,4,4)[:,:2].reshape(128,4)
    a=np.zeros_like(yy,dtype=float)
    for it in range(96):
        a+=2*yy/(1+np.exp(np.clip(yy*(K@a),-300,300)))/128
    return a
def project(s):
    A=np.load('H-'+s+'.npy',allow_pickle=False).astype(float)
    assert A.shape[0]==4608
    Z,sing,_=np.linalg.svd(A[C].T,full_matrices=False)
    rank=int((sing>sing[0]*max(A[C].shape)*np.finfo(float).eps).sum())
    assert rank==len(C)
    R=np.linalg.qr(np.random.default_rng(124).normal(size=(A.shape[1],rank)),mode='reduced')[0]
    D={'rank':rank,'features':A.shape[1],'singular':sing}
    for j,M in enumerate([Z,R]):
        assert np.allclose(M.T@M,np.eye(rank))
        B=A[U]-(A[U]@M)@M.T
        b=np.sqrt(np.mean(np.sum(B**2,axis=1)))
        E=B/b;K=E@E.T
        a=fit(K)
        Q=np.linalg.qr(a,mode='reduced')[0]
        V=A@(E.T@Q)/b
        actual=A@(E.T@a)/b
        assert np.max(abs(actual-V@(Q.T@a)))<1e-8
        assert np.max(abs(K@a-actual[U]))<1e-8
        if not j:assert np.max(abs(actual[C]))<1e-8
        for k,v in dict(scale=b,K=K,Q=Q,V=V).items():D[k+str(j)]=v
    np.savez_compressed('protect-'+s+'.npz',**D)
    print(s,rank,flush=True)
if __name__=='__main__':
    for s in sys.argv[1:]:project(s)
