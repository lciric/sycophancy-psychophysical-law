"""C212. Joint score with interaction order at most two including the intercepts."""
from deux import *
def lift(tag):
    if tag.startswith('only'):
        a,b=map(int,tag[-2:]);return np.c_[Q,Q[:,a]*Q[:,b]]
    return design212(tag)
def optimize(Z,y,tag,limit):
    U,L,V=np.linalg.svd(cp(Z),full_matrices=False)
    A=lift(tag).astype(float);A=A/np.linalg.norm(A,axis=0)
    W=np.c_[U*np.sqrt(len(Z)),np.ones(len(Z))]
    h=np.arange(len(y))
    def fun(r):
        score=(W@r.reshape(17,-1))@A.T
        g=score-score[h,y,None]+1
        g[h,y]=0;np.maximum(g,0,out=g)
        v=np.sum(g*g)
        g[h,y]=-np.sum(g,axis=1)
        return v,(2*((W.T@g)@A)).ravel()
    r=minimize(fun,np.zeros(17*A.shape[1]),method='L-BFGS-B',jac=True,
           options={'maxiter':limit,'maxcor':8,'gtol':.03,'ftol':1e-14})
    w=(V.T*np.sqrt(len(Z))/L)@r.x.reshape(17,-1)[:-1]
    b=r.x.reshape(17,-1)[-1]-Z.mean(0)@w
    gap=zcheck(Z,y,A@w.T,b@A.T)
    return np.vstack([w,b])/np.linalg.norm(lift(tag),axis=0),gap,r.nit
def main():
    H=[];J=[];L=[]
    for models in ('01','012'):
        Z,y,*_=setup(models,'two')
        for tag in ['two','weak']+['only'+str(i)+str(j) for i,j in itertools.combinations(range(7),2)
                 if len({i,j}&{0,3})==1 and (models=='01' or len({i,j}&{0,4})==1)]:
            W,gap,n=optimize(Z,y,tag,180)
            print(models,tag,round(gap,4),n,flush=True)
            L.append(dict(models='m'+models,tag=tag,steps=n,advantage=rnd(gap)))
            if gap<1e-4:continue
            A=lift(tag)
            scale=32
            B=np.array([round(k*2**scale) for k in W[-1]],dtype=object)
            P=A.astype(int)@B
            WW,price,r,(u,v)=compress(Z,y,W[:-1],np.asarray(P,dtype=float)/(2**scale),A)
            assert np.array_equal(price,P)
            H.append(dict(models='m'+models,tag=tag,scale=32,radius=r,approx=round(float(r),11),
                          row=u,other=v,constants=' '.join(map(str,B))))
            for i,z in enumerate(WW):
                J.append(dict(models='m'+models,tag=tag,i=i,values=' '.join(map(str,z))))
    if H:emit('compact',H);emit('coefficients',J)
    emit('recherche',L)
if __name__=='__main__':main()
