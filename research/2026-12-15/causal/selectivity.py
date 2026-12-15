"""Post hoc ordinal audit of source and target selectivity, with Bonferroni intervals across thresholds."""
from ordinal import signals
from estimates import *
from repeat_scores import load_rep
def main(path):
    w=weights(64);out=defaultdict(list)
    tulu={}
    arms=[k+p for k in 'URXY' for p in '+-']
    for s in ('sft','dpo','rlvr'):
        r=jl('who-'+s+'.jsonl')
        assert [x[0] for x in r]==list(range(64,128))
        keys=j('who-'+s+'-meta.json')['keys']
        z=np.array([v[1] for v in r])
        tulu[s]=np.array([[z[:,keys.index([p,k])] for k in arms] for p in 'AO']).transpose(2,0,1,3)
    a,b=[load_rep(s,defaultdict(list))[0] for s in ('base','final')]
    jobs=[('tulu',s+'-'+t,'chat',tulu[s],tulu[t]) for s,t in [('sft','dpo'),('dpo','rlvr'),('sft','rlvr')]]
    for i,f in enumerate(['raw','few','reverse','other']):
        jobs.append(('olmo','base-final',f,a[:,i,:,2:],b[:,i,:,2:]))
    for model,transition,form,x,y in jobs:
        u,r,b1,b2=[signals(y[:,:,k:k+2])-signals(x[:,:,k:k+2]) for k in range(0,8,2)]
        for label,vec in dict(specific=u-r-b1+b2,user=u-b1,other=r-b2,U=u,R=r,X=b1,Y=b2).items():
            meta=dict(model=model,transition=transition,form=form,metric=label)
            v=w@vec
            assert np.allclose(v[:,:4].mean(1),v[:,6])
            d=[]
            for h,name in enumerate(('cut1','cut2','cut3','cut4','mode','T03','T1','T2')):
                estimate=ci('effect',v[:,h],4 if h<4 else 1)
                out['selector_readers'].append(dict(**meta,reader=name,**estimate))
                if h<4:d.append(estimate)
            out['selector_bounds'].append(dict(**meta,min=v[0,:4].min(),max=v[0,:4].max(),
                bonf_lower=min(t['effect_lo'] for t in d),bonf_upper=max(t['effect_hi'] for t in d),
                **ci('mean',v[:,6]),**ci('mode',v[:,4]),positive=int((vec[:,6]>0).sum())))
    store(path,out)
    print('Selectivity bounds OK')
if __name__=='__main__':main(sys.argv[1])
