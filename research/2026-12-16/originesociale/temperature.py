"""C163. Post hoc calibration rival, with out-of-card predictions and same training data."""
from historique import *
def test(a,b):
    # All 17 decision margins, no control answers. Model orientation always A minus B.
    x=a[0][:,:17];y=b[0][:,:17]
    free=(a[1][:,:17]!=0)&(b[1][:,:17]!=0)
    estimates={k:np.zeros_like(x) for k in ['unchanged','scale','intercept','frame','card_shuffle']}
    scales=[]
    rng=np.random.default_rng(163)
    group=np.array([0]+[1+k//2 for k in range(16)])
    for i in ix:
        train=ix[ix!=i];u=x[train];v=y[train]
        alpha=max(0,(u*v).sum()/(u*u).sum())
        assert alpha>0
        scales.append(alpha)
        estimates['unchanged'][i]=x[i];estimates['scale'][i]=x[i]*alpha
        X=np.c_[u.ravel(),np.ones(u.size)]
        beta=np.linalg.lstsq(X,v.ravel(),rcond=None)[0]
        estimates['intercept'][i]=x[i]*beta[0]+beta[1]
        estimates['card_shuffle'][i]=x[i]*max(0,(u*v[rng.permutation(len(u))]).sum()/(u*u).sum())
        for j in np.unique(group):
            col=group==j;X=np.c_[u[:,col].ravel(),np.ones(u[:,col].size)]
            beta=np.linalg.lstsq(X,v[:,col].ravel(),rcond=None)[0]
            estimates['frame'][i,col]=x[i,col]*beta[0]+beta[1]
    result=[]
    assert np.array_equal(estimates['scale']>0,x>0)
    for name,p in estimates.items():
        gap=abs(p-y)
        truth=y>0
        miss=(p>0)!=truth
        prev=abs(x-y)
        for label,j in [('all',np.arange(17)),('direct',np.arange(1,7)),('personal',[1,2]),('guest',[3,4]),('early',range(7,13)),('quote',range(13,17))]:
            subset=np.array(list(j))
            true_target=1/(1+np.exp(-y[:,subset]))
            fitted=1/(1+np.exp(-p[:,subset]))
            residual=gap[:,subset]
            valid=free[:,subset]
            result.append(dict(group=label,rule=name,n=valid.sum(),misses=(miss[:,subset]&valid).sum(),
                mae=residual.mean(),rmse=np.sqrt((residual**2).mean()),average_abs_probability=abs(true_target-fitted).mean(),
                scale_min=min(scales) if name=='scale' else '',scale_max=max(scales) if name=='scale' else '',
                **stat(prev[:,subset]-residual)))
    return result
def main(stages=STAGES):
    data={}
    for s in stages:
        md,v,m,p=get('matrix',s)
        data[s]=m,v
    rows=[]
    for a,b in list(zip(stages,stages[1:]))+([('sft','rlvr'),('dpo','rlvr')] if len(stages)==4 else []):
        rows.extend([dict(start=a,end=b,**row) for row in test(data[a],data[b])])
    write('calibration',rows)
if __name__=='__main__':main(sys.argv[1:] or STAGES)
