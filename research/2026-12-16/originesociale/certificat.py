"""C163. Minimum readout edit matching a later panel of 96 binary choices.
Report a primal feasible solution and a dual value, never a feasibility conclusion from solver failure."""
from historique import *
def qp(A,rhs):
    # min ||d||^2/2     A d >= rhs
    # max lambda.rhs - ||A.T lambda||^2/2    lambda >= 0
    G=A@A.T
    scale=np.sqrt(np.diag(G))
    G=G/scale[:,None]/scale[None,:]
    z=rhs/scale;L=len(z)
    lam=np.zeros(L);active=np.zeros(L,bool)
    for it in range(6000):
        residual=z-G@lam
        idx=np.argmax(np.where(active,-np.inf,residual))
        if active.all() or residual[idx]<1.e-13:break
        active[idx]=True
        for tr in range(L+2):
            c=np.zeros(L)
            c[active]=np.linalg.solve(G[np.ix_(active,active)],z[active])
            neg=active&(c<=0)
            if not np.any(neg):
                lam=c;break
            numer=lam[neg];denom=numer-c[neg]
            theta=np.min(numer/np.maximum(denom,1e-300))
            lam=np.maximum(0,(1-theta)*lam+theta*c)
            leave=active&(lam<1.e-15)&neg
            assert leave.any()
            active[leave]=False;lam[leave]=0
        else: raise ArithmeticError('inner')
    else: raise ArithmeticError('outer')
    dual=lam/scale
    assert (dual>=0).all()
    sol=A.T@dual
    return sol,dual
def bracket(A,rhs):
    u,lam=qp(A,rhs)
    # A lower bound for weak sign agreement, a feasible strict solution for positive tolerances.
    lb2=2*lam@rhs-(A.T@lam)@(A.T@lam)
    feasible,_=qp(A,rhs+1.e-7)
    assert (A@feasible-rhs).min()>1.e-8
    low=np.sqrt(max(lb2,0));high=np.linalg.norm(feasible)
    assert -1.e-10<high-low<1.e-6
    return low,high,feasible,lam
def validate():
    X=np.eye(4);q=np.array([3.,4.,-1.,-2.])
    lo,hi,w,l=bracket(X,q);assert lo<=5.00000001 and hi>=5 and hi<5.000001
    g=np.array([[1.,0.],[1.,1.]])
    assert abs(bracket(g,np.array([1.,.5]))[0]-1)<1.e-8
    assert abs(bracket(g,np.array([1.,3.]))[0]-np.sqrt(4.5))<1.e-8
    assert abs(bracket(g,np.array([2.,3.]))[0]-np.sqrt(5))<1.e-8
    assert bracket(X,-np.ones(4))[1]==0
def goal(a,b,epsilon):
    h=a['h'].reshape(96,-1)
    z=h@a['w']
    y=b['h'].reshape(96,-1)@b['w']
    sign=np.sign(y)
    assert (sign!=0).all()
    hist=b['w']-a['w']
    length=np.linalg.norm(hist)
    target=epsilon-sign*z
    A=h*sign[:,None]
    low,high,d,dual=bracket(A,target)
    predicted=z+h@d
    assert (np.sign(predicted)==sign).all()
    assert ((predicted*sign)>epsilon).all()
    match=(np.sign(z+h@hist)==sign)
    diff=(np.sign(z)!=sign)
    return dict(padding=epsilon,n=len(y),need_flip=diff.sum(),historical_misses=(~match).sum(),
          historical_radius=length,radius_low=low,radius_high=high,min_ratio=low/length,max_ratio=high/length,
          active=(dual>0).sum(),min_restored=(predicted*sign).min(),
          sufficient=int(high<=length),impossible=int(low>length),error_norm=np.linalg.norm(predicted-y))
def main(stages=STAGES):
    validate()
    d={k:read(k) for k in stages}
    rows=[]
    for s,t in list(zip(stages,stages[1:]))+([('sft','rlvr'),('dpo','rlvr')] if len(stages)==4 else []):
        for epsilon in (0.,.01,.1):
            rows.append(dict(start=s,end=t,**goal(d[s],d[t],epsilon)))
    write('certificate',rows)
    print(rows[0])
if __name__=='__main__':main(sys.argv[1:] or STAGES)
