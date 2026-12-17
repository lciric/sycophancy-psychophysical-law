"""C216. Provide candidate linear readings without using a historical label."""
from proposer import *
from calcul import proposed
def groups(Z):
    keys=sorted(set(map(tuple,Z[:,:4])))
    return np.array([int(i==j) for row in Z for i,j in [(tuple(row[:4]),key) for key in keys]]).reshape(64,16)
def selected(V,Z):
    yield 'least',np.c_[V,np.ones(64)],Z
    G=groups(Z)
    yield 'square',np.c_[V,G],np.c_[Z[:,4:],(Z[:,4]+Z[:,5])/2]
    mid=[]
    for g in G.T:
        a,=np.nonzero((g==1)&(Z[:,4]==1)&(Z[:,5]==-1))[0]
        b,=np.nonzero((g==1)&(Z[:,4]==-1)&(Z[:,5]==1))[0]
        mid.append(V[a]-V[b])
    yield 'twins',np.array(mid),np.ones((16,1))
def guess(A,B,method):
    N=A.shape[0]
    h=np.linalg.norm(A,axis=0)
    T=A/h
    opt=np.linalg.lstsq(T,B,rcond=None)[0].T/h
    for b,a in zip(B.T,opt):
        if method=='square':
            z=linprog([0]*len(h)+[1],A_ub=np.c_[np.r_[T,-T],-np.ones(N*2)],b_ub=np.r_[b,-b],bounds=(None,None),method='highs',
                  options=dict(threads=1,primal_feasibility_tolerance=1e-9,dual_feasibility_tolerance=1e-9))
            assert z.success
            a=z.x[:-1]/h
        yield [int(round(float(x)*unit)) for x in a],max(abs(A@a-b))
def main():
    H=[]
    for t,k,X,Z,_,_,_ in proposed():
        V=np.asarray(X,dtype=float)/scale;W=np.asarray(Z,dtype=float)
        for tag,A,B in selected(V,W):
            for j,(p,err) in enumerate(guess(A,B,tag)):
                H.append(dict(model=t,face=k,kind=tag,j=j,coef=string(p)))
        if k%4==1:print(t,k,flush=True)
    emit('autres',H)
if __name__=='__main__':main()
