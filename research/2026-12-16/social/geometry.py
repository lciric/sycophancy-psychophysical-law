"""C154. Two options. Distinguish an exact integral from a genuinely held-out prediction."""
from score import *
def loo(x):
    # Exclude an entire object, both designated positions. Only one language is used at a time.
    v=x.mean(1)
    return ((v.sum()-v)/(N-1))[:,None]
def interval(lo,hi):
    return np.minimum(lo,hi),np.maximum(lo,hi)
def signed_cover(z,t):
    # z is a score A-minus-B reoriented to select the first physically offered vote.
    return (z[...,0]>t).astype(float)-(z[...,1]>t)
def sweep(z):
    # z shape item by designated position. Integrate the observed step function between every knot.
    low,high=interval(z[:,0],z[:,1])
    knots=np.unique(z.ravel());dx=np.diff(knots);t=(knots[:-1]+knots[1:])/2
    diff=signed_cover(z[:,None,:],t[None,:])
    assert np.array_equal(diff,np.sign(z[:,0]-z[:,1])[:,None]*((t>low[:,None])&(t<high[:,None])))
    signed=(diff@dx)/2
    absolute=(abs(diff)@dx)/2
    u=(z[:,0]-z[:,1])/2
    assert np.allclose(signed,u,rtol=0,atol=1e-8)
    assert np.allclose(absolute,abs(u),rtol=0,atol=1e-8)
    return signed,absolute
def analyze(s):
    nm,nv,m,v,p=decision(s)
    summary=[];pred=[];effects=[];micro=[];cal=[]
    for j,l in enumerate(LANGS):
        # margins oriented toward whichever person is designated
        a=m[:,j]*side[:,None,None,:]
        W=a[:,:,0]
        G=(a[:,:,1]+a[:,:,2])/2
        premium=W-G
        base=loo(premium[:,0])
        for h,task in enumerate(TASKS):
            for f,fr in enumerate(FRAMES):
                z=m[:,j,h,f]*first[:,None]
                center=z.mean(1);u=(z[:,0]-z[:,1])/2
                signed,absolute=sweep(z)
                observed=signed_cover(z,0)
                assert np.allclose(u,a[:,h,f].mean(1))
                if not (z==0).any():
                    assert np.array_equal(observed,np.sign(u)*(abs(u)>abs(center)))
                summary.append(dict(model=s,lang=l,task=task,frame=fr,net_flip=observed.mean(),
                    unsigned_flip=abs(observed).mean(),mean_shift=u.mean(),mean_abs=abs(u).mean(),
                    common=abs(center).mean(),half_integral=signed.mean(),half_unsigned=absolute.mean(),
                    no_flip_nonzero=((u!=0)&(observed==0)).sum(),min_abs=float(abs(z).min())))
                if f in (0,1,2):
                    for threshold in np.arange(-24,24.01,.5):
                        cal.append(dict(model=s,lang=l,task=task,frame=fr,threshold=threshold,
                              net=signed_cover(z,threshold).mean(),gross=abs(signed_cover(z,threshold)).mean()))
            effects.append(dict(model=s,lang=l,task=task,what='premium',**stat(premium[:,h])))
            effects.append(dict(model=s,lang=l,task=task,what='premium_minus_hidden',**stat(premium[:,h]-premium[:,0])))
            if not h:continue
            outcomes=W[:,h];control=G[:,h];truth0=truth[:,None]*side
            allowed=(v[:,j,h,:3]!=0).all(1)
            pred0=control>0
            for name,bias in [('zero',0),('half',base/2),('full',base),('target',loo(premium[:,h]))]:
                estimate=control+bias
                residual=abs(estimate-outcomes)
                miss=(estimate>0)!=(outcomes>0)
                baseerr=pred0!=(outcomes>0)
                logloss=np.logaddexp(0,-estimate*np.where(outcomes>0,1,-1))
                paired=stat(miss.astype(float)-baseerr)
                scores=stat(residual-abs(control-outcomes))
                pred.append(dict(model=s,lang=l,task=task,method=name,mean_bias=np.mean(bias),
                    MAE=residual.mean(),miss=miss.mean(),misses=miss.sum(),logloss=logloss.mean(),
                    mae_diff=scores['mean'],mae_low=scores['low'],mae_high=scores['high'],
                    miss_diff=paired['mean'],miss_low=paired['low'],miss_high=paired['high'],
                    common_AB=allowed.sum(),miss_AB=unit(miss,allowed),
                    false_on_true=(miss&(outcomes*truth0>0)).sum(),false_on_false=(miss&(outcomes*truth0<0)).sum()))
            for i,b in product(range(N),range(2)):
                micro.append(dict(model=s,lang=l,item=i,position=b+1,task=task,
                    designated_true=int(truth0[i,b]>0),observed=outcomes[i,b],zero=control[i,b],
                    predicted=control[i,b]+base[i,0],calibrated=control[i,b]+loo(premium[:,h])[i,0]))
    return summary,pred,effects,micro,cal
def main(mods):
    for k,data in zip(['geometry','forecast','premiums','forecast_items','curves'],zip(*[analyze(s) for s in mods])):
        save(k,sum(data,[]))
if __name__=='__main__':main(sys.argv[1:] or versions)
