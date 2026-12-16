"""C199. Post hoc search for the minimum interaction order. Integer witnesses are checked separately."""
from ordre import *
from contre import basis

def primitive(v):
    a=gcd(*v)
    return [int(x//a) for x in v] if a else v
def annihilate(A):
    # Unknown positive masses w, one per selected inequality. Primitive integer row operations.
    H=[primitive(list(map(int,v))) for v in A if any(v)]
    n=len(H[0]);tops=[];pivot=[]
    for j in range(n):
        pos=min((k for k,r in enumerate(H) if r[j]),key=lambda k:(abs(H[k][j]).bit_length(),k),default=None)
        if pos is None:continue
        row=H.pop(pos);a=row[j]
        tops.append(row);pivot.append(j)
        for k,r in enumerate(H):
            if r[j]:
                b=r[j];g=gcd(a,b)
                H[k]=primitive([u*(a//g)-v*(b//g) for u,v in zip(r,row)])
    if len(pivot)!=n-1:return
    free=next(j for j in range(n) if j not in pivot)
    z=[0]*n;z[free]=1
    for j,r in reversed(list(zip(pivot,tops))):
        q=sum(u*v for u,v in zip(z,r))
        z=[v*r[j] for v in z];z[j]=-q;z=primitive(z)
    if z[free]<0:z=[-v for v in z]
    if min(z)>0:return z

def dual(A,X,Y,H,i,j):
    rng=np.random.default_rng(199)
    for it in range(3):
        q=len(A)
        r=linprog(rng.random(q),A_eq=sparse.csr_matrix(np.vstack([A.T,np.ones(q)])),
                   b_eq=np.r_[np.zeros(A.shape[1]),1.],bounds=(0,None),method='highs-ds',options={'time_limit':35})
        if not r.success:continue
        ix=np.flatnonzero(r.x>1.e-10)
        D=np.array(dyadic(X),dtype=object)
        u,v=i[ix],j[ix]
        Z=(D[u,:,None]*(Y[u]-Y[v])[:,None,:]).reshape(len(ix),-1)
        C=np.c_[Z,H[u]-H[v]]
        print('dual support',len(ix),flush=True)
        w=annihilate(C.T)
        if w is None:continue
        assert max(abs(np.array(w,dtype=object)@C))==0
        return dict(state='blocked',support=' '.join(str(x*128+y) for x,y in zip(u,v)),
                  weights=' '.join(map(str,w)),bias='',gap='')
    return None

def obtain2(X,Y,level):
    mean=X.mean(axis=0)
    U,s,V=np.linalg.svd(X-mean,full_matrices=False)
    n=len(X)
    H=basis(Y,level)[:,1:].astype('int64')
    d=X.shape[1]*7+H.shape[1]
    D=Y[:,None,:]-Y[None,:,:]
    used=(D!=0).sum(axis=2)==1
    for step in range(12):
        if step==11:used=~np.eye(n,dtype=bool)
        i,j=np.where(used);q=len(i)
        C=(U[i,:,None]*D[i,j,None,:]).reshape(q,-1)
        A=np.c_[C,(H[i]-H[j])/np.sqrt(n)]
        r=linprog(np.zeros(d),A_ub=-A,b_ub=-np.ones(q),bounds=(None,None),method='highs-ipm',options={'time_limit':45})
        if not r.success:
            print('diagnostic',level,q,r.status,flush=True)
            return dual(A,X,Y,H,i,j) if r.status==2 else None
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
            if gap<=0:return None
            return dict(state='readable',support='',gap=gap,weights=' '.join(map(str,W.ravel())),bias=' '.join(map(str,beta)))
        used|=(gaps<.5)
def main(out):
    rows=[]
    for key,X,Y in grids_read():
        if key['model']=='smol' and key['mode']=='strong':continue
        for level in range(2,7):
            z=obtain2(X,Y,level)
            print(*key.values(),level,z and z['state'],flush=True)
            if not z:z=dict(state='open',support='',weights='',bias='',gap='')
            rows.append(dict(**key,degree=level,**z))
            write('degre',rows,out)
            if z['state']=='readable':break
if __name__=='__main__':replay199(main,['degre'])
