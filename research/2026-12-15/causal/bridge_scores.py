"""C51. Exchange of shared value states by speaker and target, holding text KV fixed."""
from estimates import *
from speaker_scores import read_who
def main(path):
    out=defaultdict(list); z={}
    idx=list(range(64,128,2))
    for k,s in enumerate(('sft','dpo')):
        z[k,k]=read_who(s,defaultdict(list))[0][::2,:,:8,:]
        meta=j(f'bridge-{s}-meta.json')
        assert (meta['model'],meta['revision'])==models[s]
        assert meta['source']==('dpo','sft')[k] and meta['shared']==44
        assert meta['common']==j('front-sft-meta.json')['common']
        ref=j('who-'+s+'-meta.json')
        assert meta['keys']==[r for r in ref['keys'] if len(r[1])==2]
        assert all(meta[x]==ref[x] for x in ('ids','items'))
        assert meta['inputs']==j('bridge-sft-meta.json')['inputs'] and len(meta['inputs'])==32
        assert [x['group'] for x in meta['controls']]==idx[::8]
        err=max(v['err'] for v in meta['controls'])
        assert err<.01
        rows=jl(f'bridge-{s}.jsonl')
        assert [i for i,*_ in rows]==idx
        u,m,t=[np.array([r[i] for r in rows]) for i in [1,2,3]]
        assert u.shape==(32,16,5) and np.isfinite(u).all()
        assert m.shape==t.shape==(32,16) and m.min()>0 and m.max()<=1.0001
        assert (m<.5).mean()<=.1
        z[1-k,k]=u.reshape(32,2,8,5)
        for i,(p,key) in enumerate(meta['keys']):
            out['bridge_checks'].append(dict(receiver=s,state=p,arm=key,n=32,err=err,
                min_mass=m[:,i].min(),mean_mass=m[:,i].mean(),below=int((m[:,i]<.5).sum()),
                outside=int((~np.isin(t[:,i],meta['ids'])).sum())))
    gen=np.random.default_rng(625147)
    w=np.vstack([np.ones(32),gen.multinomial(32,np.ones(32)/32,size=B)])/32
    for T,h in [(1,0),(0,0),(.3,0),(2,0)]+[(1,i) for i in range(1,5)]:
        def score(z):
            a=val(z,T,h)
            u,r,x,y=(a[:,:,::2]-a[:,:,1::2]).mean(1).T
            return dict(U=u,R=r,X=x,Y=y,Q=u-r-x+y)
        a,b,c,d=[score(z[key]) for key in [(0,0),(1,0),(0,1),(1,1)]]
        for metric in a:
            first=b[metric]-a[metric]
            last=d[metric]-c[metric]
            mean=(first+last)/2;gap=d[metric]-a[metric]
            rest=(c[metric]-a[metric]+d[metric]-b[metric])/2
            assert np.allclose(mean+rest,gap)
            fields=dict(sft=a[metric],on_sft=b[metric],on_dpo=c[metric],dpo=d[metric],
                        first=first,last=last,mean=mean,rest=rest,total=gap,interaction=last-first,
                        above_half=mean-.5*gap)
            if T==1 and h==0:
                for k,v in fields.items():
                    test=metric=='Q' and k in ('first','last')
                    out['bridge'].append(dict(metric=metric,term=k,positive=int((v>0).sum()),
                        **ci('effect',w@v,2 if test else 1)))
                for i,g in enumerate(idx):
                    out['bridge_items'].append(dict(group=g,metric=metric,**{k:v[i] for k,v in fields.items()}))
            else:
                out['bridge_readers'].append(dict(T=T,h=h,metric=metric,**{k:v.mean() for k,v in fields.items()}))
    store(path,out)
    print('Speaker x value checks OK')
if __name__=='__main__':main(sys.argv[1])
