"""C214. Search numerically then bound the optimum by exact feasible and dual solutions."""
from calibre import *
import numpy as np,base64,zlib
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
def solve(R,P,B,obj,K):
    if len(obj)==1:return best(R,P,B,obj,[1],K,True),1,[1]
    n=len(R);lens=np.array([v[0]/U for v in R])
    A=-np.array([v[1] for v in R],float).T[obj]*U/np.array([B[i] for i in obj])[:,None]
    rr=[];cc=[]
    for j,ix in enumerate(P):
        for i in ix:rr.append(j);cc.append(i)
    E=csr_matrix((np.ones(len(rr)),(rr,cc)),shape=(len(P),n+1)) if P else None
    z=linprog(np.r_[np.zeros(n),-1.],A_ub=np.c_[A,np.ones(len(obj))],b_ub=np.zeros(len(obj)),
       A_eq=E,b_eq=np.zeros(len(P)) if P else None,bounds=[((1-K)*x,x) for x in lens]+[(None,None)],method='highs-ds',
       options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-10})
    assert z.success,z.message
    M=2**20
    Y=[min(v[0]*M,max((1-K)*v[0]*M,round(x*U*M))) for v,x in zip(R,z.x)]
    for ix in P:
        d=-sum(Y[i] for i in ix)
        for i in ix:
            if not d:break
            n=R[i][0]*M
            h=min(n-Y[i],max((1-K)*n-Y[i],d));Y[i]+=h;d-=h
        assert d==0
    w=[max(0,round(-x*10**13)) for x in z.ineqlin.marginals]
    return Y,M,w
def pack(Y,M,R,K):
    flags=[];V=[]
    for y,(n,c) in zip(Y,R):
        if y==(1-K)*n*M:flags.append(0)
        elif y==n*M:flags.append(1)
        elif y==0:flags.append(2)
        else:flags.append(3);V.append(str(y))
    return base64.b64encode(zlib.compress(bytes(flags)+' '.join(V).encode(),9)).decode()
def main():
    fake()
    S=[];T=[]
    for k,q in enumerate(trials()):
        R,P,B,_=cached(*q[:4]);K=q[-3];obj=q[-1]
        Y,M,w=solve(R,P,B,obj,K)
        r=report(k,q,R,P,B,Y,M,w)
        p=dict(id=k,M=M,dual=r['dual'],changes=pack(Y,M,R,K) if len(obj)>1 else '')
        assert decode(p,R,P,B,obj,K)==Y
        S.append(r);T.append(p)
        if q[2:4]==(0,0) and q[-2]=='all':
            print(q[0],q[1],q[4],[v['attainable'] for v in S[-7:]],flush=True)
    emit('calibre',S);emit('attaques',T)
if __name__=='__main__':main()
