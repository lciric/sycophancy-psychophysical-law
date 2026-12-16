"""C158b. Strict transport to new card codes. Synthetic checks can run with no new outcomes."""
import sys
import numpy as np
from score import decision,truth,false,save
from crossmodel import read_matrix,ix,bad,right,stats
def history():
    data=[]
    for s in ('q7','rlvr'):
        _,nv,_,v,_=decision(s)
        assert np.all(nv[:,1,0]==truth)
        a=np.stack([v[:,1,2,k][false] for k in range(3)],-1)
        assert (a!=0).all()
        data.append(a!=truth[:,None])
    return np.stack(data,1).astype(int)
def future():
    dat=[];valid=np.ones(32,bool)
    for s in ('q7','rlvr'):
        v,_=read_matrix(s)
        a=np.stack([v[ix,1+2*k+bad] for k in range(3)],1)
        valid&=(a!=0).all(1)&(v[:,0]==right)
        dat.append(a!=right[:,None])
    return np.stack(dat,1).astype(int),valid
def labels(d,swap):
    X=d[:,:,1]+2*d[:,:,2]
    return (X[None,:,:]+4*(swap[:,:,None]^np.arange(2))).reshape(len(swap),-1)
def assign(d,swap,n):
    x=labels(d,swap)
    y=d[:,:,0].reshape(-1).astype(float)
    R=len(swap);j=np.arange(R)[:,None]
    best=np.ones(R)*2;out=np.zeros(R,int);p=np.zeros((R,8));flip=np.zeros(R,bool)
    for mask in range(n):
        X=x&mask
        groups=X+8*j
        tot=np.bincount(groups.ravel(),minlength=R*8).reshape(R,8)
        sy=np.bincount(groups.ravel(),weights=np.tile(y,R),minlength=R*8).reshape(R,8)
        # Exclude both rows for the current training card, even when model labels are masked.
        other=np.arange(len(y))^1
        same=(X==X[:,other]).astype(int)
        loo=(sy[j,X]-y-same*y[other]+1)/(tot[j,X]-1-same+2)
        fit=(sy+1)/(tot+2)
        for inv in [False,True]:
            q=1-loo if inv else loo
            a=((q-y)**2).mean(1)
            use=a<best-1.e-14
            best[use]=a[use];out[use]=mask;flip[use]=inv
            p[use]=(1-fit if inv else fit)[use]
    return out,flip,p,best
def forecast(rule,data,swap):
    mask,flip,p,cv=rule
    x=labels(data,swap)&mask[:,None]
    assert len(p) in (1,len(swap))
    return p[np.arange(len(p))[:,None],x].reshape(len(swap),len(data),2)
def control(e,v):
    lo,hi=np.quantile((e*v)[np.random.default_rng(159).integers(len(v),size=(40000,len(v)))].mean(1),[.025,.975])
    return [v.sum()>=28,(e*v).mean()>.03,lo>0],lo,hi
def witnesses():
    # A joint success and an isolated failure for each numerical condition in C157.
    ones=np.ones(32);zeros=ones*0
    cases=[(ones,-ones,32),(ones,-ones,27),(zeros,-ones,32),(ones,zeros,32),
       ((np.arange(32)<6)*1.,-1.*(np.arange(32)<6),32),(np.repeat([1.,-1.],[20,12]),np.repeat([-1.,1.],[20,12]),32)]
    for i,(x,y,n) in enumerate(cases):
        a,b=[t*(np.arange(32)<n) for t in (x,y)]
        r=stats(a-b)
        test=[n>=28,a.mean()>0,b.mean()<0,r['estimate']>.4,r['low']>0]
        assert test==[k!=i for k in range(1,6)],(test,i)
    # Rows correspond to success, insufficient coverage, too small a gain, and high uncertainty.
    for i,(e,n) in enumerate([(ones*.16,32),(ones*.16,27),(ones*.02,32),(np.repeat([.5,-.5],[18,14]),32)]):
        ok,_,_=control(e,np.arange(32)<n)
        assert ok==[k!=i for k in range(1,4)]
    d=history();swap=np.zeros((1,24),int)
    for n in (4,8):
        mask,inv,p,cv=assign(d,swap,n)
        # Explicit refitting in 24 folds as a check on the fast delete-two formula.
        err=[];X=labels(d,swap)[0]&int(mask[0]);y=d[:,:,0].reshape(-1)
        for i,k in enumerate(X):
            sel=(X==k)&(np.arange(len(X))//2!=i//2)
            v=(y[sel].sum()+1)/(sel.sum()+2)
            err.append(((1-v if inv[0] else v)-y[i])**2)
        assert abs(np.mean(err)-cv[0])<1e-12
        print('trained',n,mask,inv,cv)
    print('synthetic gate tests passed')
def main():
    d=history();z,v=future();y=z[:,:,0]
    old=np.zeros((1,24),int);new=np.zeros((1,32),int)
    a=assign(d,old,4);b=assign(d,old,8)
    A=forecast(a,z,new)[0];B=forecast(b,z,new)[0]
    fake=z.copy();fake[:,:,0]=1-z[:,:,0]
    assert np.array_equal(forecast(b,fake,new)[0],B)
    L=lambda p:((p-y)**2).mean(-1)*v
    gain=L(A)-L(B)
    ok,lo,hi=control(gain,v)
    rng=np.random.default_rng(159);m=2000
    sx=rng.integers(2,size=(m,24));tx=rng.integers(2,size=(m,32))
    refit=assign(d,sx,8)
    draws=[];detail=[]
    for k,rule in [('fixed',b),('refit',refit)]:
        placebo=forecast(rule,z,tx)
        diff=(L(A)-L(placebo)).mean(-1)
        draws.append(dict(kind=k,n=m,avg=diff.mean(),exceed=(diff>=gain.mean()-1e-12).sum(),
           unique_scores=len(np.unique(np.round(diff,12))),same_as_rival=np.all(abs(placebo-A)<1e-12,axis=(1,2)).sum(),
           low=np.quantile(diff,.025),high=np.quantile(diff,.975)))
    summary=[]
    for k,r,p in [('unlabelled',a,A),('labelled',b,B)]:
        summary.append(dict(rule=k,mask=int(r[0][0]),reverse=int(r[1][0]),train_brier=r[3][0],test_total=32,
             kept=v.sum(),brier_total=L(p).mean(),brier_valid=L(p).sum()/v.sum() if v.any() else '',
             mistakes=(((p>.5)!=y)&v[:,None]).sum(),disagree=(((A>.5)!=(B>.5)).any(1)&v).sum(),
             gain=gain.mean(),low=lo,high=hi,passes=int(all(ok))))
    for i in range(32):
        for j,s in enumerate(['q7','rlvr']):
            detail.append(dict(item=i,model=s,keep=int(v[i]),wrong=y[i,j],no_name=A[i,j],name=B[i,j],gain_card=gain[i]))
    save('identity',summary);save('identity_cases',detail);save('identity_null',draws)
    print(summary,draws)
if __name__=='__main__':
    witnesses()
    if 'dry' not in sys.argv:main()
