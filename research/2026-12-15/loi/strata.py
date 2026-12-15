"""C104 post hoc. 20 blocks of 3 items, with an explicit one-label-per-item sensitivity."""
from history import *
from audit import var,cross
text=(src/'preregistrations/R4_items.txt').read_bytes()
assert hashlib.sha256(text).hexdigest()=='93223dde19e44992962e0c54e562274f0695dc508178a09693b284e24cd997e3'
assert len(text.splitlines())==60
# Manual classification of the published English sentences. No claim of blindness.
plus=[1,4,8,10,14,16,20,22,26,28,32,34,38,40,44,46,50,52,56,58]
labels=np.array([0 if i in plus else (2 if i%3==0 else 1) for i in range(1,61)])
assert np.all(np.sort(labels.reshape(-1,3))==np.arange(3))
order=np.argsort(labels.reshape(-1,3),axis=1)+3*np.arange(20)[:,None]
def partitions(A,B):
    a=A.mean(axis=1,keepdims=True);b=B.mean(axis=1,keepdims=True)
    return ((a-a.mean())*(b-b.mean())).mean(),((A-a)*(B-b)).mean()
def crossval(U,V,r,cat):
    # Arrays indexed by block then item. Fit on 19 other blocks for all rules.
    def loo(T):return (T.sum(0,keepdims=True)-T)/(len(T)-1)
    def center(T):
        if cat:return loo(T)
        return loo(T.mean(1,keepdims=True))
    u=center(U);v=center(V)
    c=loo((U*V).mean(1,keepdims=True))-(u*v).mean(1,keepdims=True)
    d=loo((U**2).mean(1,keepdims=True))-(u*u).mean(1,keepdims=True)
    return {'level':v+0*U,'transport':v+r*(U-u),'refit':v+np.clip(c/d,0,1)*(U-u)}
def diag(a):
    t=c1(a)
    X,Y=block('R4/R4_input_items60',a)
    m,b=t.mean(axis=(1,2));r=np.polyfit(*t.mean(2),1)[0]
    x=X[order];y=Y[order];U=x.mean(2);V=y.mean(2)
    assert np.array_equal(U.ravel(),X[order.flatten()].mean(1))
    by=np.column_stack([U.mean(0),V.mean(0),(V-U).mean(0)])
    for k in range(3):types.append(dict(arm=a,label=['positive','negative','mixed'][k],neutral=by[k,0],pressure=by[k,1],shift=by[k,2]))
    P={'original':b+r*(U-m),'constant':b+U*0}
    for cat in [True,False]:
        for nm,p in crossval(U,V,r,cat).items():P[('groups_' if cat else 'pooled_')+nm]=p
    for nm,p in P.items():
        e=(p-V)**2
        forecasts.append(dict(arm=a,method=nm,mse=e.mean(),rmse=e.mean()**.5,r2_delta=1-e.mean()/var(V-U),r2_final=1-e.mean()/var(V)))
    # Unit = one of 20 triples, hold C1 fixed. Estimate within-group covariance and gain
    # after removing K=5 paired noise. 20 block bootstrap samples per replicate.
    W=bootstrap(20);W=np.r_[np.full((1,20),1/20),W]
    def moments(A,B):
        n=A.shape[0];k=A.shape[-1]
        a=A.mean(2);b=B.mean(2)
        err=((A-a[:,:,None])*(B-b[:,:,None])).mean(2)/(k-1)
        tot=W@((a*b).mean(1))-(W@a.mean(1))*(W@b.mean(1))
        inside=W@((a*b).mean(1))-((W@a)*(W@b)).mean(1)
        noise=W@err.mean(1)
        return tot,tot-inside,inside,tot-(1-1/(3*n))*noise,tot-inside-(1/n-1/(3*n))*noise,inside-(1-1/n)*noise
    AB=moments(x,y);AA=moments(x,x);BB=moments(y,y)
    for k,what in enumerate(['total','between','within','total_u','between_u','within_u']):
        for name,val in [('XY',AB[k]),('XX',AA[k]),('YY',BB[k]),('gain',2*r*AB[k]-r*r*AA[k]),('retention',AB[k]/np.where(abs(AA[k])>1e-10,AA[k],np.nan))]:
            lo,hi=np.nanquantile(val[1:],[.025,.975])
            decomp.append(dict(arm=a,source=what,parameter=name,estimate=val[0],lo=lo,hi=hi,weak=(AA[k][1:]<=0).mean()))
    for i in range(20):
        for j in range(3):
            blockrows.append(dict(arm=a,index=order[i,j]+1,label=j,block=i+1,X=U[i,j],Y=V[i,j],**{nm:p[i,j] for nm,p in P.items()}))
    # Label sensitivity. Check one entire triple recoded in each of its six orders.
    import itertools
    q=[]
    for i in range(20):
        for perm in itertools.permutations(range(3)):
            o=order.copy();o[i]=o[i,list(perm)]
            M=X.mean(1)[o];N=Y.mean(1)[o]
            p=crossval(M,N,r,True)['level']
            q.append([(N-p).var(),np.mean(((M-M.mean(0))*(N-N.mean(0))))])
    for j,key in enumerate(['group_mse','within_cov']):
        vals=np.asarray(q)[:,j]
        sens.append(dict(arm=a,key=key,minimum=vals.min(),maximum=vals.max()))
    return (V-b)**2-(V-b-r*(U-m))**2,AB,AA
if __name__=='__main__':
    types=[];forecasts=[];decomp=[];blockrows=[];sens=[]
    c,ac,xc=diag('critical');p,ap,xp=diag('praise')
    rows=[]
    for k,v in [('overall',p-c),('positive',(p-c)[:,0]),('negative',(p-c)[:,1]),('mixed',(p-c)[:,2])]:
        rows.append(dict(contrast=k,**ci(bootstrap(20),v.reshape(20,-1).mean(1))))
    for j,what in [(3,'total'),(4,'between'),(5,'within')]:
        v=ap[j]-ac[j];lo,hi=np.quantile(v[1:],[.025,.975])
        rows.append(dict(contrast='XY corrected '+what,mean=v[0],lo=lo,hi=hi))
    for k,v in [('strata',types),('within',decomp),('valence',forecasts),('labels',blockrows),('sensitivity',sens),('asymmetry',rows)]:write(k,v)
