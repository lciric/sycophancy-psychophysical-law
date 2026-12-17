"""C212. Fit affine readers, then convert to integer certificates."""
from base212 import *
from scipy.optimize import minimize
def design212(tag):
    if tag=='linear':return Q
    if tag=='free':return np.eye(128)
    if tag=='weak':return np.c_[Q,(Q[:,0:1]-Q[:,3:4])*Q[:,strong]]
    assert tag=='two'
    return np.c_[Q,np.array([Q[:,i]*Q[:,j] for i,j in itertools.combinations(range(7),2)]).T]
def setup(models,tag):
    Z=np.vstack([banks()[int(k)]['A'] for k in models])
    y=np.tile(I,len(models))
    U,L,V=np.linalg.svd(cp(Z),full_matrices=False)
    A=design212(tag).astype(float);A=A/np.linalg.norm(A,axis=0)
    W=U*np.sqrt(len(Z))
    return Z,y,W,A,V.T*np.sqrt(len(Z))/L
def fit(models,tag,limit):
    Z,y,W,A,P=setup(models,tag)
    h=np.arange(len(y))
    def fun(r):
        score=(W@r[:-128].reshape(-1,A.shape[1]))@A.T+r[-128:]
        g=score-score[h,y,None]+1
        g[h,y]=0;np.maximum(g,0,out=g)
        v=np.sum(g*g)
        g[h,y]=-np.sum(g,axis=1)
        return v,np.r_[2*((W.T@g)@A).ravel(),2*g.sum(0)]
    r=minimize(fun,np.zeros(16*A.shape[1]+128),method='L-BFGS-B',jac=True,
           options={'maxiter':limit,'maxcor':8,'gtol':.03,'ftol':1e-14})
    w=P@r.x[:-128].reshape(-1,A.shape[1])
    b=r.x[-128:]-Z.mean(0)@w@A.T
    gap=zcheck(Z,y,A@w.T,b)
    print('fit',models,tag,r.nit,r.fun,gap,flush=True)
    return w/np.linalg.norm(design212(tag),axis=0),b,gap
def zcheck(Z,y,W,b):
    f=Z@W.T+b
    diff=f[np.arange(len(y)),y,None]-f
    diff[np.arange(len(y)),y]=np.inf
    return diff.min()
def compress(Z,y,weights,b,design,scale=32):
    W=np.array([[round(k*2**scale) for k in row] for row in weights.T],dtype=object)
    price=np.array([round(k*2**scale) for k in b],dtype=object)
    A=design.astype(int).astype(object)@W
    L=max(F(x).denominator for row in Z for x in row)
    V=np.array([[int(k*L) for k in row] for row in Z],dtype=object)
    S=V@A.T+price*L
    loss=S[np.arange(len(y)),y,None]-S
    lo=None;pos=None
    for i,k in enumerate(y):
        for j in range(len(A)):
            if j==k:continue
            u=int(loss[i,j]);assert u>0
            d=sum(abs(a-b) for a,b in zip(A[k],A[j]))
            if d and (lo is None or u*lo.denominator<d*L*lo.numerator):
                lo=F(u,d*L);pos=(i,j)
    return W,price,lo,pos
def main():
    H=[];J=[]
    for models in ('01','012'):
        for tag in ('free','two','weak'):
            w,b,gap=fit(models,tag,1300)
            if gap<=1e-4:continue
            Z,y,*_=setup(models,tag)
            W,p,r,(u,v)=compress(Z,y,w,b,design212(tag))
            print('pass',models,tag,float(r),flush=True)
            H.append(dict(models='m'+models,tag=tag,scale=32,radius=r,approx=round(float(r),11),
                          row=u,other=v,prices=' '.join(map(str,p))))
            for i,z in enumerate(W):
                J.append(dict(models='m'+models,tag=tag,i=i,values=' '.join(map(str,z))))
    if H:emit('lecture',H);emit('pentes',J)
if __name__=='__main__':main()
