"""C216. Candidate Chebyshev fits. Only integer inequalities are used to certify conclusions."""
from base216 import *
import numpy as np,warnings
from scipy.optimize import linprog,OptimizeWarning
warnings.filterwarnings('ignore',category=OptimizeWarning)
def fit(A,B):
    A=np.asarray(A,dtype=float);B=np.asarray(B,dtype=float)
    n,m=A.shape
    u=A.mean(0);h=A.std(0)
    T=np.c_[(A-u)/h,np.ones(n)]
    M=np.c_[np.r_[T,-T],-np.ones(n*2)]
    out=[]
    for b in B.T:
        z=linprog([0]*(m+1)+[1],A_ub=M,b_ub=np.r_[b,-b],bounds=(None,None),method='highs',
                  options=dict(threads=1,primal_feasibility_tolerance=1e-9,dual_feasibility_tolerance=1e-9))
        assert z.success,z.message
        c=z.x[:-2]/h
        q=np.r_[c,z.x[-2]-c@u]
        err=np.abs(np.c_[A,np.ones(n)]@q-b).max()
        assert abs(err-z.fun)<1e-6
        out.append((string([int(round(x*unit)) for x in q]),err))
    return out
def main():
    H=[]
    for (t,k),X,Z,_ in tables():
        V=np.array(X,dtype=float)/scale
        W=np.array(Z,dtype=float)
        errs=[]
        for kind,A,B in [('forward',W,V),('inverse',V,W)]:
            p=fit(A,B)
            errs.append(max(e for v,e in p))
            for j,(v,e) in enumerate(p):H.append(dict(model=t,face=k,kind=kind,j=j,coef=v))
        print(t,k,*map(rnd,errs),flush=True)
    emit('proposition',H)
if __name__=='__main__':main()
