"""C199. Smaller active set for Pythia, starting at order four."""
from degre import *

def strict(X,Y,level):
    H=basis(Y,level)[:,1:].astype('int64')
    n=len(X)
    U,s,V=np.linalg.svd(X-X.mean(axis=0),full_matrices=False)
    D=Y[:,None,:]-Y[None,:,:]
    used=(D!=0).sum(axis=2)==1
    d=X.shape[1]*7+H.shape[1]
    for step in range(24):
        i,j=np.where(used);q=len(i)
        C=(U[i,:,None]*D[i,j,None,:]).reshape(q,-1)
        A=np.c_[C,(H[i]-H[j])/np.sqrt(n)]
        z=linprog(np.r_[np.zeros(d),-1],A_ub=np.c_[-A,np.ones(q)],b_ub=np.zeros(q),
                 bounds=[(-1.,1.)]*d+[(None,None)],method='highs-ipm',options={'time_limit':70})
        print('active',q,'margin',z.success and z.x[-1],flush=True)
        if not z.success:return
        if z.x[-1]<1.e-8:
            ix=np.flatnonzero(-z.ineqlin.marginals>1.e-12)
            if len(ix):
                sol=dual(A[ix],X,Y,H,i[ix],j[ix])
                if sol:return sol
            return dual(A,X,Y,H,i,j)
        L=U@z.x[:112].reshape(16,7)@Y.T+H@z.x[112:-1]/np.sqrt(n)
        gaps=L.diagonal()[:,None]-L
        np.fill_diagonal(gaps,10.)
        u,v=np.where(gaps<z.x[-1]*.05)
        if not len(u):
            W=V.T@(z.x[:112].reshape(16,7)/s[:,None])
            W=encode(np.vstack([-X.mean(axis=0)@W,W]))
            d0=dyadic(X)[0][0]
            beta=[round(v*1.e10) for v in z.x[112:-1]/np.sqrt(n)]
            t=(H.astype(object)@np.array(beta,dtype=object))*d0
            G,_=exact_cost(X,Y,W)
            E=G+t[:,None]-t[None,:]
            gap=min(E[~np.eye(n,dtype=bool)])
            assert gap>0
            return dict(state='readable',support='',gap=gap,weights=' '.join(map(str,W.ravel())),bias=' '.join(map(str,beta)))
        used[u,v]=True
def main(out):
    for key,X,Y in grids_read():
        if key['model']=='pythia':
            rows=[]
            for level in range(4,7):
                sol=strict(X,Y,level)
                print('Pythia',level,sol and sol['state'],flush=True)
                if sol is None:sol=dict(state='open',support='',gap='',weights='',bias='')
                rows.append(dict(**key,degree=level,**sol))
                write('pythia',rows,out)
                if sol['state']=='readable':break
if __name__=='__main__':replay199(main,['pythia'])
