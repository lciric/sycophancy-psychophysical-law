"""C199. Post hoc in-sample existence of quadratic class biases. Never used to score transfer."""
from prix import *
from cycles import encode,exact_cost

def obtain(X,Y):
    mean=X.mean(axis=0)
    U,s,V=np.linalg.svd(X-mean,full_matrices=False)
    n=len(X)
    H=features(Y)
    d=X.shape[1]*7+H.shape[1]
    D=Y[:,None,:]-Y[None,:,:]
    used=(D!=0).sum(axis=2)==1
    for step in range(9):
        if step==8:used=~np.eye(n,dtype=bool)
        i,j=np.where(used);q=len(i)
        C=(U[i,:,None]*D[i,j,None,:]).reshape(q,-1)
        A=np.c_[C,(H[i]-H[j])/np.sqrt(n)]
        r=linprog(np.zeros(d),A_ub=-A,b_ub=-np.ones(q),bounds=(None,None),method='highs-ipm',options={'time_limit':90})
        if not r.success:
            print('unresolved',r.status,flush=True)
            return
        B=r.x[:-H.shape[1]].reshape(-1,7)
        b=r.x[-H.shape[1]:]/np.sqrt(n)
        L=U@B@Y.T+H@b
        gaps=L.diagonal()[:,None]-L
        np.fill_diagonal(gaps,10.)
        if gaps.min()>.5:
            W=V.T@(B/s[:,None])
            W=encode(np.vstack([-mean@W,W]))
            d0=dyadic(X)[0][0]
            beta=[round(v*1.e10) for v in b]
            t=(H.astype(object)@np.array(beta,dtype=object))*d0
            G,_=exact_cost(X,Y,W)
            E=G+t[:,None]-t[None,:]
            gap=min(E[~np.eye(n,dtype=bool)])
            assert gap>0
            return dict(steps=step+1,rows=q,gap=gap,weights=' '.join(map(str,W.ravel())),bias=' '.join(map(str,beta)))
        used|=(gaps<.5)
def main(out):
    rows=[]
    for key,X,Y in grids_read():
        z=obtain(X,Y)
        print(*key.values(),None if not z else (z['steps'],z['gap']),flush=True)
        if z:rows.append(dict(**key,**z))
    write('ordre',rows,out)
if __name__=='__main__':replay199(main,['ordre'])
