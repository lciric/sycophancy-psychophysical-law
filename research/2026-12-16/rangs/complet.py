"""C199. Post hoc full constraint check after an inconclusive Pythia separation by cuts."""
from cycles import *

def all_orders(X,Y):
    n,d=X.shape
    M=X-X.mean(axis=0)
    U,s,V=np.linalg.svd(M,full_matrices=False)
    D=Y[:,None,:]-Y[None,:,:]
    i,j=np.where(~np.eye(n,dtype=bool));q=len(i)
    C=(U[i,:,None]*D[i,j,None,:]).reshape(q,-1)
    E=sparse.csr_matrix((np.r_[np.ones(q),-np.ones(q)],(np.tile(np.arange(q),2),np.r_[i,j])),shape=(q,n))
    A=sparse.hstack([sparse.csr_matrix(C),E,-np.ones((q,1))],format='csr')
    L=d*7+n
    out=linprog(np.r_[np.zeros(L),-1.],A_ub=-A,b_ub=np.zeros(q),
             bounds=[(-1.,1.)]*(d*7)+[(None,None)]*n+[(0,None)],method='highs-ipm',options={'time_limit':160})
    if not out.success:return None,'lp_'+str(out.status),None
    if out.x[-1]<1.e-9:return None,'small_gap',float(out.x[-1])
    W=V.T@(out.x[:d*7].reshape(d,7)/s[:,None])
    return np.vstack([-X.mean(axis=0)@W,W]),'solution',float(out.x[-1])

def main(out):
    rows=[]
    for key,X,Y in grids_read():
        if key['model']!='pythia':continue
        for scope in ('cube','external_held0','external_held1'):
            ids=np.arange(len(Y)) if scope=='cube' else np.flatnonzero(Y.prod(axis=1)==(1 if scope.endswith('1') else -1))
            W,state,score=all_orders(X[ids],Y[ids])
            r=dict(**key,scope=scope,n=len(ids),status=state,gap_lp=score,certified=0,local='',within='',gap='',weights='',potentials='',ids='')
            if W is not None:
                z=cert({},X[ids],Y[ids],W,ids)
                r.update(z)
            rows.append(r);print(scope,state,score,r['certified'],flush=True)
    write('complet',rows,out)
if __name__=='__main__':replay199(main,['complet'])
