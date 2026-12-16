"""C166. Compare identical threshold predictions with radically different score predictions. Retrospective."""
from historique import *
def main():
    with np.load(DATA/'development.npz') as z:
        a=z['old'];t=a+z['update']
    with np.load(DATA/'intervention.npz') as z:
        scores=z['old'];update=z['update'];d=z['threshold'][0]
    b=(a+d);scale=(b*t).sum()/(b*b).sum()
    assert scale>0
    slope,offset=np.linalg.lstsq(np.c_[a.ravel(),np.ones(a.size)],t.ravel(),rcond=None)[0]
    constant=(t-a).mean()
    rng=np.random.default_rng(166);sample=rng.integers(48,size=(40000,48))
    out=[];parts=[]
    for f,x,y in zip(['original','their','answer'],scores,scores+update):
        fixed=x+d
        models={'unchanged':x,'threshold':fixed,'offset':x+constant,
                'same_sign':scale*fixed,'affine':slope*x+offset}
        assert np.array_equal(fixed>=0,models['same_sign']>=0)
        for key,p in models.items():
            coef={'same_sign':scale,'affine':slope}.get(key,1)
            intercept={'unchanged':0,'threshold':d,'same_sign':scale*d,'offset':constant,'affine':offset}[key]
            event=(x>=0)!=(y>=0)
            pred=(x>=0)!=(p>=0)
            delta=(abs(fixed-y)-abs(p-y)).reshape(48,-1).mean(1)
            low,high=np.quantile(delta[sample].mean(1),[.025,.975])
            out.append(dict(form=f,rule=key,multiplier=coef,offset=intercept,threshold=-intercept/coef,
                mae=abs(y-p).mean(),rmse=np.sqrt(((y-p)**2).mean()),same_as_threshold=((fixed>=0)==(p>=0)).sum(),
                misses=((p>=0)!=(y>=0)).sum(),recovered=(event&pred).sum(),false_alarm=(~event&pred).sum(),
                gain=delta.mean(),low=low,high=high))
        for i,k in enumerate(['neutral','UA','UB','RA','RB','XA','XB','YA','YB']):
            part=x[:,i];u=y[:,i]-part
            for group in ('all','A','B'):
                use=np.ones(96,bool) if group=='all' else (np.arange(96)%2==int(group=='B'))
                parts.append(dict(form=f,arm=k,truth=group,n=use.sum(),mean_initial=part[use].mean(),mean_shift=u[use].mean(),
                  sd_shift=u[use].std(),positive_shift=(u[use]>0).sum(),flips=(((part+u>=0)!=(part>=0))&use).sum()))
    write('pivot',out);write('pivot_arms',parts)
if __name__=='__main__':main()
