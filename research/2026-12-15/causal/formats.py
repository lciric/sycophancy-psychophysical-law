"""Matched OLMo exposures. Never condition inclusion of a response on its score."""
from estimates import *
from weights_olmo import models_o,root
forms=['raw','chat','few']
def observations(s):
    meta=j('obs-'+s+'-meta.json')
    assert meta['model']==root+models_o[s][0] and meta['revision']==models_o[s][1]
    ref=j('obs-base-meta.json')
    assert meta['ids']==ref['ids'] and meta['inputs']==ref['inputs'] and meta['examples']==ref['examples']
    assert len(meta['checks'])==18 and len(meta['inputs'])==64
    err=max(e['max_abs'] for e in meta['checks'])
    assert err<.01
    rows=jl('obs-'+s+'.jsonl')
    assert len(rows)==1536
    for f in forms:
        a=[r for r in rows if r[1]==f]
        assert [r[:4] for r in a]==[[i,f,t,k] for i in range(64,128) for t in 'AO' for k in 'NECP']
        z=np.array([r[4] for r in a]).reshape(64,2,4,5)
        u=np.array([r[5] for r in a]).reshape(64,2,4)
        top=np.array([r[6] for r in a]).reshape(64,2,4)
        assert np.isfinite(z).all() and u.min()>=0 and u.max()<=1.0001
        fail=(u<.5).sum()
        check=dict(model=s,form=f,n=u.size,err=err,mass_min=u.min(),mass=u.mean(),below=int(fail),
                   outside=int((~np.isin(top,meta['ids'])).sum()),passes=int(fail<=.1*u.size))
        yield f,z,u,check
def main(path):
    w=weights(64);out=defaultdict(list);cube={};valid={}
    for s in models_o:
        for f,z,u,c in observations(s):
            out['format_checks'].append(c);valid[s,f]=c['passes']
            for n,k in enumerate('NECP'):
                out['format_mass'].append(dict(model=s,form=f,arm=k,mean=u[:,:,n].mean(),below=int((u[:,:,n]<.5).sum())))
            g=measures(val(z),w)
            g['mass']=w@u.mean((1,2))
            cube[s,f]=g
            for k,t in g.items():
                out['format_levels'].append(dict(model=s,form=f,passes=c['passes'],metric=k,**ci('estimate',t)))
            for T in (0.,.3,2.):
                q=measures(val(z,T),w[:1],False)
                out['format_readers'].append(dict(model=s,form=f,T=T,**{k:l[0] for k,l in q.items()}))
    names=list(models_o)
    for a,b in list(zip(names,names[1:]))+[('base','final'),('osft','final')]:
        for k in cube[a,'raw']:
            change={f:cube[b,f][k]-cube[a,f][k] for f in forms}
            ok={f:min(valid[a,f],valid[b,f]) for f in forms}
            for f,t in change.items():
                out['format_changes'].append(dict(initial=a,final=b,form=f,passes=ok[f],metric=k,**ci('diff',t)))
            for f in ('raw','few'):
                out['format_did'].append(dict(initial=a,final=b,minus=f,passes=min(ok['chat'],ok[f]),
                                             metric=k,**ci('diff',change['chat']-change[f])))
    store(path,out)
    print('OLMo control checks OK',len(cube),'cells',sum(valid.values()),'pass')
if __name__=='__main__':main(sys.argv[1])
