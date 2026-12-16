"""C199. Certify the strict optimum of a linear assignment by integer potentials."""
from parite import *
from scipy import sparse
def exact_cost(X,Y,W):
    # W acts on [1 X]. The column intercept is included for independent predictions.
    M=np.array(dyadic(X),dtype=object)
    H=np.array([[int(v) for v in row] for row in W],dtype=object)
    B=M@H
    Z=B@Y.astype(object).T
    return Z.diagonal()[:,None]-Z,B

def encode(W):
    a=1.e10
    return np.array([[round(float(u)*a) for u in r] for r in W],dtype=object)

def potentials(G):
    # Strictly positive reduced cost off the diagonal, all integer. Infeasibility here only concerns this W.
    n=len(G)
    def trial(k):
        V=G-k
        np.fill_diagonal(V,0)
        t=np.zeros(n,dtype=object)
        for _ in range(n):
            v=(V+t[:,None]).min(axis=0)
            if np.array_equal(t,v):return t
            t=v
        return None
    t=trial(1)
    if t is None:return
    q=1
    # Powers of two give a positive reserve without computing a minimum mean cycle.
    b=max(1,int(np.max(abs(G)))//1000)
    while b>1:
        v=trial(b)
        if v is not None:t=v;break
        b//=16
    A=G+t[:,None]-t[None,:]
    gap=int(A[~np.eye(n,dtype=bool)].min())
    assert gap>0
    return t,gap

def lp(X,Y):
    n,d=X.shape
    M=X-X.mean(axis=0)
    U,s,V=np.linalg.svd(M,full_matrices=False)
    D=Y[:,None,:]-Y[None,:,:]
    used=(D!=0).sum(axis=2)==1
    for step in range(18):
        i,j=np.where(used);q=len(i)
        C=(U[i,:,None]*D[i,j,None,:]).reshape(q,-1)
        E=sparse.csr_matrix((np.r_[np.ones(q),-np.ones(q)],(np.tile(np.arange(q),2),np.r_[i,j])),shape=(q,n))
        A=sparse.hstack([sparse.csr_matrix(C),E],format='csr')
        out=linprog(np.zeros(d*7+n),A_ub=-A,b_ub=-np.ones(q),bounds=(None,None),method='highs',options={'time_limit':30})
        if not out.success:return None,'lp_'+str(out.status),step+1
        H=out.x[:d*7].reshape(d,7);t=out.x[d*7:]
        scores=U@H@Y.T
        loss=scores.diagonal()[:,None]-scores+t[:,None]-t[None,:]
        np.fill_diagonal(loss,10.)
        if loss.min()>.5:
            W=V.T@(H/s[:,None])
            return np.vstack([-X.mean(axis=0)@W,W]),'lp_solution',step+1
        used|=(loss<.5)
    return None,'limit',18

def cert(key,X,Y,W,idx):
    A=encode(W);G,B=exact_cost(X,Y,A)
    out=potentials(G)
    R=dict(**key,n=len(Y),certified=int(out is not None),local=int(sum((np.sign(B)==Y).all(axis=1))),
           within=int(sum(((G>0)|np.eye(len(Y),dtype=bool)).all(axis=1))),
           gap='',weights='',potentials='',ids='')
    if out is not None:
        t,gap=out
        R.update(gap=gap,weights=' '.join(map(str,A.ravel())),potentials=' '.join(map(str,t)),ids=' '.join(map(str,idx)))
    return R
def train(X,Y):
    return np.linalg.lstsq(np.c_[np.ones(len(X)),X],Y,rcond=None)[0]
def main(out):
    G=np.array([[0,1,-1],[-1,0,1],[1,-1,0]],dtype=object)
    assert potentials(G) is None
    G=np.array([[0,-2,4],[4,0,1],[4,1,0]],dtype=object)
    assert potentials(G) is not None
    R=[];S=[]
    for key,X,Y in grids_read():
        ids=np.arange(len(Y))
        sign=Y.prod(axis=1)
        for k in (0,1,2):
            ix=ids if k==2 else ids[sign==(1 if k==0 else -1)]
            test=ids if k==2 else ids[sign!=sign[ix[0]]]
            W=train(X[ix],Y[ix])
            for s in (('cube',) if k==2 else ('held','cube')):
                p=test if s=='held' else ids
                r=cert(dict(**key,method='ols',fold=k,scope=s),X[p],Y[p],W,p)
                R.append(r)
                print(*key.values(),k,s,r['local'],r['within'],r['certified'],flush=True)
        if not R[-1]['certified']:
            W,z,d=lp(X,Y)
            S.append(dict(**key,stage=z,loops=d))
            print('structured',*key.values(),z,d,flush=True)
            if W is not None:R.append(cert(dict(**key,method='structured',fold=2,scope='cube'),X,Y,W,ids))
        else:S.append(dict(**key,stage='not_needed',loops=0))
    write('cycles',R,out);write('solveur',S,out)
if __name__=='__main__':replay199(main,['cycles','solveur'])
