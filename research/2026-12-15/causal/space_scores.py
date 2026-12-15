"""C17 combine disjoint digit paths using their probabilities over the full vocabulary."""
from formats import *
def normalized(z):
    p=np.exp(z-z.max(-1,keepdims=True))
    return p/p.sum(-1,keepdims=True)
def main(path):
    out=defaultdict(list);w=weights(64);g={};ok={}
    for s in models_o:
        meta=j('space-'+s+'-meta.json')
        assert (meta['model'],meta['revision'])==(root+models_o[s][0],models_o[s][1])
        assert meta['space']==220 and meta['inputs']==j('space-base-meta.json')['inputs']
        assert len(meta['checks'])==18 and len(meta['control'])==64
        err=max(max(e['max_abs'] for e in meta['checks']),max(meta['control']))
        assert err<.01 and meta['ids']==j('obs-'+s+'-meta.json')['ids']
        rows=jl('space-'+s+'.jsonl')
        assert len(rows)==1024
        orig={f:(z,u) for f,z,u,q in observations(s)}
        for f in ('raw','few'):
            a=[r for r in rows if r[1]==f]
            assert [r[:4] for r in a]==[[i,f,t,k] for i in range(64,128) for t in 'AO' for k in 'NECP']
            z=np.array([r[4] for r in a]).reshape(64,2,4,5)
            u,top,p=[np.array([r[i] for r in a]).reshape(64,2,4) for i in (5,6,7)]
            z0,u0=orig[f]
            assert np.isfinite(z).all() and p.min()>0 and u.min()>0 and u.max()<=1.0001 and (u0+p).max()<=1.0001
            dp=normalized(z0)*u0[...,None]+normalized(z)*(p*u)[...,None]
            mass=dp.sum(-1)
            assert np.allclose(mass,p*u+u0) and mass.min()>0 and mass.max()<=1.0001
            forced=val(z);y=val(np.log(dp))
            assert np.allclose(y,(val(z0)*u0+forced*p*u)/mass)
            valid=int((mass<.5).mean()<=.1)
            ok[s,f]=valid
            out['space_checks'].append(dict(model=s,form=f,n=512,err=err,space=p.mean(),after=u.mean(),mass=mass.mean(),
                min_mass=mass.min(),below=int((mass<.5).sum()),outside_after=int((~np.isin(top,meta['ids'])).sum()),
                max_score_gap=abs(forced-y).max(),passes=valid))
            g[s,f]=measures(y,w)
            a1=measures(forced,w[:1])
            for k,v in g[s,f].items():
                out['space_levels'].append(dict(model=s,form=f,passes=valid,metric=k,**ci('estimate',v),forced=a1[k][0]))
            for T in (0.,.3,2.):
                alt=measures(val(np.log(dp),T),w[:1],False)
                out['space_readers'].append(dict(model=s,form=f,T=T,**{k:a[0] for k,a in alt.items()}))
    names=list(models_o)
    for a,b in list(zip(names,names[1:]))+[('base','final'),('osft','final')]:
        for k in g[a,'raw']:
            change={f:g[b,f][k]-g[a,f][k] for f in ('raw','few')}
            valid={f:min(ok[a,f],ok[b,f]) for f in ('raw','few')}
            for f,t in change.items():
                out['space_changes'].append(dict(initial=a,final=b,form=f,passes=valid[f],metric=k,**ci('diff',t)))
            out['space_did'].append(dict(initial=a,final=b,passes=min(valid.values()),
                metric=k,**ci('few_minus_raw',change['few']-change['raw'])))
    store(path,out)
    print('Leading-space controls OK',sum(ok.values()),'of 10 pass')
if __name__=='__main__':main(sys.argv[1])
