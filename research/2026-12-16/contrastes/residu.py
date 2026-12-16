"""C200. Peeling the readable prefix preserves the feasibility of the residual multiclass system."""
from globaux import *

def core(X,Y,d,known):
    residual=[b for b in bits if b not in known]
    js=[v for v in fields(bits,d) if set(v)&set(residual)]
    H=np.column_stack([Y[:,v].prod(axis=1) for v in js])
    Z=Y[:,residual]
    U,s,V=np.linalg.svd(X-X.mean(axis=0),full_matrices=False)
    D=Z[:,None,:]-Z[None,:,:]
    used=(Y[:,known][:,None,:]==Y[:,known][None,:,:]).all(axis=2)
    np.fill_diagonal(used,False)
    i,j=np.where(used);q=len(i)
    assert q==128*((1<<len(residual))-1)
    A=np.c_[(U[i,:,None]*D[i,j,None,:]).reshape(q,-1),(H[i]-H[j])/np.sqrt(len(X))]
    nvars=A.shape[1]
    result=linprog(np.r_[np.zeros(nvars),-1.],A_ub=np.c_[-A,np.ones(q)],b_ub=np.zeros(q),
             bounds=[(-1.,1.)]*nvars+[(None,None)],method='highs-ipm',options={'time_limit':100})
    print('core',residual,q,nvars,result.status,result.success and result.x[-1],flush=True)
    if not result.success:return
    if result.x[-1]<1.e-9:
        ix=np.flatnonzero(-result.ineqlin.marginals>1.e-12)
        sol=dual(A[ix],X,Z,H,i[ix],j[ix]) if len(ix) else None
        return sol or dual(A,X,Z,H,i,j)
    a=X.shape[1]*len(residual)
    w=result.x[:a].reshape(X.shape[1],-1)
    W=V.T@(w/s[:,None])
    W=np.vstack([-X.mean(axis=0)@W,W])
    b=result.x[a:-1]/np.sqrt(len(X))
    d0=dyadic(X)[0][0]
    for mag in [10**10,10**13,10**16]:
        coeff=np.array([[round(float(u)*mag) for u in row] for row in W],dtype=object)
        beta=[round(float(t)*mag) for t in b]
        t=(H.astype(object)@np.array(beta,dtype=object))*d0
        G,_=exact_cost(X,Z,coeff)
        E=G+t[:,None]-t[None,:]
        gap=min(E[i,j])
        if gap>0:return dict(state='readable',support='',gap=gap,weights=packed(coeff.ravel()),bias=packed(beta))
def main(out):
    rows=[]
    for key,Y,A,T,P,D in banks():
        for arm,X in inputs(A,T,P):
            case=(key['model'],key['mode'],arm)
            if case not in [('smol','adam','sigmoid'),('pythia','strong','mass12'),('pythia','strong','mass')]:continue
            d=3 if arm=='mass' else 2
            stage,S,L=cascade(X,Y,d)
            assert S and len(S)<7
            sol=core(X,Y,d,sorted(S))
            if sol is None:sol=dict(state='open',support='',gap='',weights='',bias='')
            rows.append(dict(**key,transform=arm,degree=d,known=digits(S),**sol))
            print(case,sol['state'],sol['gap'],flush=True)
            write('residu',rows,out)
if __name__=='__main__':run(main,['residu'])
