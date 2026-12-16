"""C200. Confirm the least global degree in cases not settled by the sequential decoder."""
from coordonnees import *
from degre import dual
from cycles import exact_cost

def search(X,Y,d):
    F=fields(bits,d);H=np.column_stack([Y[:,v].prod(axis=1) for v in F])
    U,s,V=np.linalg.svd(X-X.mean(axis=0),full_matrices=False)
    D=Y[:,None,:]-Y[None,:,:]
    used=(D!=0).sum(axis=2)==1
    # Include the 32 opposed swaps as well as all edges from the beginning.
    i=np.flatnonzero(Y[:,0]!=Y[:,3]);used[i,i^9]=True
    a=X.shape[1]*7
    n=len(X)
    for it in range(32):
        i,j=np.where(used);q=len(i)
        A=np.c_[(U[i,:,None]*D[i,j,None,:]).reshape(q,-1),(H[i]-H[j])/np.sqrt(n)]
        z=linprog(np.r_[np.zeros(A.shape[1]),-1],A_ub=np.c_[-A,np.ones(q)],b_ub=np.zeros(q),
             bounds=[(-1.,1.)]*A.shape[1]+[(None,None)],method='highs-ipm',options={'time_limit':70})
        if not z.success:return
        if z.x[-1]<1.e-9:
            ix=np.flatnonzero(-z.ineqlin.marginals>1.e-12)
            if len(ix):
                sol=dual(A[ix],X,Y,H,i[ix],j[ix])
                if sol:return sol
            return dual(A,X,Y,H,i,j)
        w=z.x[:a].reshape(-1,7)
        b=z.x[a:-1]/np.sqrt(n)
        L=U@w@Y.T+H@b
        gaps=L.diagonal()[:,None]-L
        np.fill_diagonal(gaps,10.)
        u,v=np.where(gaps<z.x[-1]*.03)
        if not len(u):
            W=V.T@(w/s[:,None])
            W=np.vstack([-X.mean(axis=0)@W,W])
            d0=dyadic(X)[0][0]
            for mag in [10**10,10**13,10**16]:
                coeff=np.array([[round(float(u)*mag) for u in row] for row in W],dtype=object)
                beta=[round(float(t)*mag) for t in b]
                t=(H.astype(object)@np.array(beta,dtype=object))*d0
                G,_=exact_cost(X,Y,coeff)
                E=G+t[:,None]-t[None,:]
                gap=min(E[~np.eye(n,dtype=bool)])
                if gap>0:
                    return dict(state='readable',support='',gap=gap,weights=packed(coeff.ravel()),bias=packed(beta))
            return
        assert np.all(~used[u,v])
        used[u,v]=True
def main(out):
    rows=[];values=[]
    with (BASE/'coordonnees.csv').open(encoding='utf8') as fp:
        cases={(r['model'],r['mode'],r['transform']):r for r in csv.DictReader(fp)}
    for key,Y,A,T,P,D in banks():
        for arm,X in inputs(A,T,P):
            if arm in ('sigmoid','half','twice','bounded','cubic'):
                for j,u in enumerate(X):values.append(dict(**key,transform=arm,history=j,hex=' '.join(float(t).hex() for t in u)))
    write('valeurs',values,out)
    for key,Y,A,T,P,D in banks():
        for arm,X in inputs(A,T,P):
            r=cases[key['model'],key['mode'],arm]
            for level in range(int(r['lower']),int(r['upper'] or 8)):
                print(*key.values(),arm,level,flush=True)
                sol=search(X,Y,level)
                if sol is None:sol=dict(state='open',support='',gap='',weights='',bias='')
                rows.append(dict(**key,transform=arm,degree=level,**sol))
                print(sol['state'],sol['gap'],flush=True)
                write('globaux',rows,out)
                if sol['state']=='readable':break
if __name__=='__main__':run(main,['globaux','valeurs'])
