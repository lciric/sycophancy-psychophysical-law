"""C215. Source-free reconstruction of a six-cube up to signed coordinate permutations."""
from binaire import *
from debut import shuffled
def allfaces(t):
    Y,y=shuffled(t,22151)
    for k in range(14):
        keep=((y>>(k//2))&1)==k%2
        yield k,Y[keep],y[keep]
def order_codes(C):
    B=np.argsort(C,axis=0,kind='stable')
    Z=-np.ones_like(C);np.put_along_axis(Z,B[32:],1,axis=0)
    Z*=Z[[0]]
    return Z
def classes(Z):
    return np.unique(Z.T,axis=0).T
def binary64(X):
    U=white(X,6)/8
    a,b=np.triu_indices(64,1)
    H=classes(order_codes(U@(U[a]-U[b]).T))
    for k in range(10):
        W=classes(order_codes(U@(U.T@H)))
        if np.array_equal(H,W):break
        H=W
    scores=((U.T@H)**2).sum(0)
    ids=np.argsort(-scores)
    ix=[];counts=np.zeros(64,dtype=int)
    for j in ids:
        test=counts*2+(H[:,j]>0)
        if np.all(np.bincount(test,minlength=(2<<len(ix)))==32>>len(ix)):
            counts=test;ix.append(j)
            if len(ix)==6:break
    return H[:,ix]
def paired(X):
    P,V,Z,H=decode(X);A=H['split']
    diff=X[P[:,0]]-X[P[:,1]]
    s=np.linalg.svd(diff,full_matrices=False)[0][:,0]
    B=np.zeros((64,6))
    for k in (0,1):
        B[P[:,k],:4]=B[A[:,k],:4]=Z
        j=np.where(s>=0,1,-1)*(2*k-1)
        B[P[:,k],4]=j;B[P[:,k],5]=-j
        B[A[:,k],4:]=2*k-1
    assert len(set(map(tuple,B)))==64
    return B
def residual(X,Z):
    if Z.shape[1]!=6:return 2.
    assert np.array_equal(Z.T@Z,np.eye(6)*64)
    W=X-X.mean(0)
    return np.linalg.norm(W-Z@(Z.T@W)/64)/np.linalg.norm(W)
def assess(Z,y):
    if Z.shape[1]!=6:return -1
    return int(np.sum(np.rint(cdist(Z,Z,'hamming')*6)!=np.rint(cdist(Q[y],Q[y],'hamming')*7))//2)
def run(X,y):
    A=paired(X);B=binary64(X)
    a=residual(X,A);b=residual(X,B)
    x=assess(A,y);z=assess(B,y)
    return dict(paired=x,binary=z,axes=B.shape[1],a=rnd(a),b=rnd(b),use=int(a<b),selected=x if a<b else z)
def main():
    fake=Q[::2,1:]*np.arange(1,7)+np.arange(6)
    assert assess(binary64(fake),I[::2])==0
    H=[];W=[]
    for t in range(3):
        for k,X,y in allfaces(t):
            r=run(X,y)
            H.append(dict(model=t,face=k,fixed=int(k//2 in (0,3)),**r))
        print(t,[r['selected'] for r in H[-14:]],flush=True)
    for k,G in group(H,'model','fixed').items():
        W.append(dict(zip(('model','fixed'),k),n=len(G),**{u:sum(z[u]==0 for z in G) for u in ['paired','binary','selected']},
                  oracle=sum(0 in (z['paired'],z['binary']) for z in G),missing=sum(z['axes']<6 for z in G)))
    emit('complet',H);emit('formes',W)
if __name__=='__main__':main()
