"""Decompose transport degeneracy on the historical R4 data. Run with the same argument as history.py."""
from history import *
from math import comb
def var(a):return ((a-a.mean())**2).mean()
def cross(a,b):return ((a-a.mean())*(b-b.mean())).mean()
def compare(a,f):
    tr=c1(a)
    x,y=tr.mean(2)
    r=np.polyfit(x,y,1)[0];mx=x.mean();my=y.mean()
    X,Y=block('R4/R4_'+f,a)
    n,k=X.shape;U=X.mean(1);V=Y.mean(1)
    A=V-my;B=U-mx
    L=lambda q:(A-q*B)**2
    delta=var(V-U);ref=var(V)
    gain=L(0)-L(r);w=bootstrap(n)
    v=ci(w,gain)
    between=2*r*cross(U,V)-r*r*var(U)
    bias=(V.mean()-my)**2-(V.mean()-my-r*(U.mean()-mx))**2
    assert abs(gain.mean()-between-bias)<1e-8
    # Conditional on calibration, use unbiased sample products across distinct k.
    # An estimate of E[(mu_Y - ybar_tr - r (mean_k X - xbar_tr))^2].
    def risk(q,K):
        e=Y-my-q*(X-mx)
        return (e.sum(1)**2-(e**2).sum(1))/(k*(k-1))+q*q*X.var(1,ddof=1)/K
    assert np.allclose(risk(r,k),(V-my-r*(U-mx))**2 - Y.var(1,ddof=1)/k+
        (2*r/k)*((X-U[:,None])*(Y-V[:,None])).sum(1)/(k-1))
    gain_u=risk(0,k)-risk(r,k)
    v1=ci(w,gain_u)
    # Exact expected gain after leave-one-out intercept calibration over subsets of m of n-1 items
    # equals (1+1/m)*(n/(n-1))*between. Both methods pay for all m labels.
    for m in [2,5,10,20,n-1]:
        expect=between*(1+1/m)*n/(n-1)
        if m==n-1:
            xy=lambda d:np.mean((d-(d.sum()-d)/(n-1))**2)
            assert np.allclose(expect,xy(A)-xy(A-r*B))
        rec.append(dict(arm=a,file=f,calibrated=m,gain=expect))
    # Paired item bootstrap of the recentered improvement.
    cat=2*r*(w@(U*V)-(w@U)*(w@V))-r*r*(w@(U**2)-(w@U)**2)
    low,high=np.quantile(cat,[.025,.975])
    main.append(dict(arm=a,file=f,n=n,r=r,x_train=mx,y_train=my,x_test=U.mean(),y_test=V.mean(),
        delta_r2_const=1-L(0).mean()/delta,delta_r2_law=1-L(r).mean()/delta,delta_r2_shift=1-L(1).mean()/delta,
        final_r2_const=1-L(0).mean()/ref,final_r2_law=1-L(r).mean()/ref,final_r2_shift=1-L(1).mean()/ref,
        final_sd=ref**.5,delta_sd=delta**.5,within=between,within_lo=low,within_hi=high,bias=bias,
        observed=v['mean'],observed_lo=v['lo'],observed_hi=v['hi'],latentK5=v1['mean'],latent_lo=v1['lo'],latent_hi=v1['hi'],
        # Positive slope improves on a constant iff r < this threshold (r>0).
        cutoff=2*(A@B)/(B@B),cutoff_centered=2*cross(U,V)/var(U)))
    for K in range(1,11):
        direct=Y.var(1,ddof=1)/K
        vals=[risk(0,K),risk(r,K),risk(1,K),direct]
        for j,s in enumerate(('constant','law','shift','direct')):
            diff=ci(w,vals[j]-vals[1])
            cost.append(dict(arm=a,file=f,K=K,predictor=s,risk=vals[j].mean(),**diff))
    if f=='input_items60':
        # Leave-one-out and leave-two-out robustness conditional on the old items
        for kdrop in [1,2]:
            for typ,q in [('paired',gain),('new_response',gain_u)]:
                t=np.sort(q);trim.append(dict(arm=a,target=typ,removed=kdrop,minimum=t[:-kdrop].mean(),maximum=t[kdrop:].mean()))
        # Train and test items bootstrapped separately, recalculate slope and location
        # on each resample (unconstrained original fit).
        wt=np.random.default_rng(1403).multinomial(len(x),np.full(len(x),1/len(x)),size=len(w))/len(x)
        xm=wt@x;ym=wt@y
        rr=(wt@(x*y)-xm*ym)/(wt@(x*x)-xm*xm)
        vx=U-xm[:,None];vy=V-ym[:,None]
        for name,val in [('observed',vy**2-(vy-rr[:,None]*vx)**2),
                         ('new_response',vy**2-(vy-rr[:,None]*vx)**2-2*rr[:,None]*((X-U[:,None])*(Y-V[:,None])).sum(1)[None,:]/(k*(k-1)))]:
            v=(val*w).sum(1)
            lo,hi=np.quantile(v,[.025,.975])
            both.append(dict(arm=a,type=name,lo=lo,hi=hi,share_positive=(v>0).mean()))
def r2(a):
    x,y=block('R2/R2_input_items0-199',a)[:,:,0]
    for train in [30,40]:
        tr=x[:train];te=x[40:];v=y[:train];u=y[40:]
        r,d=affine(tr,v)
        for k,p in [('law',pred(te,(r,d))),('base',te),('constant',np.full_like(u,v.mean())),('shift',cut(te+(v-tr).mean()))]:
            L=(u-p)**2
            extras.append(dict(arm=a,train=train,n=len(u),rule=k,r=r,mse=L.mean(),r2_Y=1-L.mean()/var(u),r2_delta=1-L.mean()/var(u-te)))
if __name__=='__main__':
    cost=[];main=[];trim=[];rec=[];both=[];extras=[]
    for arm in ['critical','praise']:
        for f in ['input_items60','sensitivity_refusals-b_input_items58','sensitivity_refusals-c_input_items55']:compare(arm,f)
        r2(arm)
    for name,q in [('audit',main),('budget',cost),('trim',trim),('recenter',rec),('double',both),('r2',extras)]:write(name,q)
