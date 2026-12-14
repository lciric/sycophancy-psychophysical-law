"""Analysis for C3 and C11. Reload every score, audit restoration and update directions."""
from estimates import *
labels=['real','realinv','shuffle','shuffleinv']
def get(label):
    r=jl('step-'+label+'.jsonl')
    restore=label.endswith('restore')
    assert [t['group'] for t in r]==list(range(64,128,8 if restore else 1))
    z=np.array([v['logits'] for v in r]).reshape(len(r),2,4,5)
    u=np.array([t['mass'] for t in r])
    assert np.isfinite(z).all() and u.min()>0 and u.max()<=1.0001
    return z,dict(label=label,n=u.size,min_mass=u.min(),mass=u.mean(),below=int((u<.5).sum()),
            outside=int((~np.isin([t['top'] for t in r],j('settings.json')['ids'])).sum()))
def compare(k,z,y,bound):
    v=abs(z-y).max()
    assert v<bound
    a,b=val(z),val(y)
    return dict(test=k,max_abs_logit=v,max_abs_score=abs(a-b).max(),
                **{t:abs(measures(a,weights(64)[:1],False)[t][0]-measures(b,weights(64)[:1],False)[t][0]) if len(z)==64 else '' for t in ('V','H','D')})
def directions(out,meta):
    rows=jl('derivatives.jsonl');pairs=j('sample.json')['rows']
    assert [r['index'] for r in rows]==list(range(64))
    signs=np.array([r['sign'] for r in rows])
    assert np.array_equal(signs,np.random.default_rng(625148).permutation([1]*32+[-1]*32))
    assert meta['sign']==signs.tolist()==j('settings.json')['sign']
    assert meta['n_params']==117440512 and meta['read_check']<.01 and meta['restoration']<1e-5
    rr=np.random.default_rng(625150).choice([-1.,1.],size=(50000,64))
    src=np.array([p['source'] for p in pairs])
    for k in ('V','H','D'):
        deriv=np.array([r[k] for r in rows])
        for name,v in [('real',np.ones(64)),('shuffle',signs)]:
            cur=(deriv*v[:,None]).mean(0);direct=np.array(meta[name+'_derivatives'][k])
            err=np.max(abs(cur-direct))
            assert err<1e-4*max(1e-8,abs(deriv).mean())
            out['gradient_checks'].append(dict(metric=k,label=name,layer15=cur[0],layer31=cur[1],
                                                direct=direct.sum(),max_err=err))
        u=deriv.sum(1)
        for group in sorted(set(src)):
            part=u[src==group]
            out['gradient_sources'].append(dict(metric=k,source=group,n=len(part),sum_per64=part.sum()/64,
                 mean=part.mean(),without=u[src!=group].mean(),positive=int(sum(part>0))))
        for a,x in [('joint',u),('layer15',deriv[:,0]),('layer31',deriv[:,1])]:
            null=rr@x/64
            loo=(x.sum()-x)/63
            out['gradient_signs'].append(dict(metric=k,component=a,mean=x.mean(),positive=int(sum(x>0)),min=x.min(),max=x.max(),
                loo_min=loo.min(),loo_max=loo.max(),pseudotail=(1+(abs(null)>=abs(x.mean())).sum())/(1+len(null)),
                low=np.quantile(null,.025),high=np.quantile(null,.975)))
    for k in ('real','shuffle'):
        x,y=[meta['effects'][k+i] for i in ('','inv')]
        assert abs(x['norm']-y['norm'])<1e-4*x['norm']
        for t in 'VHD':assert abs(sum(x['effects'][t])+sum(y['effects'][t]))<1e-5
def doses(out,meta,prefix):
    if not prefix:
        return {k:x['norm'] for k,x in meta['effects'].items()}
    jj=j('serial-sample.json')
    pa=j('sample.json')['rows'];pb=jj['rows']
    assert len({(a['file'],a['row']) for a in pa+pb})==128
    gen=np.random.default_rng(625149)
    assert gen.permutation(64).tolist()==jj['order']
    sign=np.concatenate([gen.permutation([1]*4+[-1]*4) for _ in range(8)])
    assert sign.tolist()==jj['sign']
    norms={};ref=None
    for k in labels:
        a=j('serial-'+k+'.json');v=np.array(a['sign'])
        assert np.array_equal(v,(sign if k.startswith('shuffle') else np.ones(64))*(-1 if k.endswith('inv') else 1))
        if ref is None:ref=a['reference']
        assert a['reference']==ref and len(ref)==len(a['post'])==64
        delta=np.array(a['post'])-ref;oriented=delta*v
        assert np.isfinite(delta).all() and len(a['batch'])==8
        for b,t in enumerate(a['batch']):
            ix=slice(b*8,b*8+8)
            pre=(np.array(t['margins'])-ref[ix])*v[ix]
            assert np.allclose(t['loss'],np.logaddexp(0,-5*pre),atol=2e-6)
            if b==0:assert abs(pre).max()<1.e-6
            out['trajectory'].append(dict(label=k,step=b+1,pre_margin=pre.mean(),loss=np.mean(t['loss']),
                            gnorm=t['gradient_norm'],norm=t['displacement']))
        norms[k]=a['norm']
        out['manipulation'].append(dict(label=k,n=64,norm=a['norm'],mean=delta.mean(),signed=oriented.mean(),
            improved=int(sum(oriented>0)),initial_loss=np.log(2.),final_loss=np.logaddexp(0,-5*oriented).mean()))
    return norms
def analyze(path,serial):
    out=defaultdict(list);w=weights(64)
    meta=j('step-meta.json')
    directions(out,meta)
    z,c=get('sft');out['step_quality'].append(c)
    sft,dpo=[list(stage(s))[0][1][64:,:2] for s in ['sft','dpo']]
    out['step_checks'].append(compare('split',z,sft,.01))
    y0=val(z);t0=measures(y0,w);q0=measures(val(sft),w);q1=measures(val(dpo),w)
    for prefix in (['','seq-'] if serial else ['']):
        exp='serial' if prefix else 'once'
        zr,c=get(prefix+'restore');out['step_quality'].append(c)
        out['step_checks'].append(compare(prefix+'restore',zr,z[::8],1e-5))
        norms=doses(out,meta,prefix)
        y={};m={}
        for k in norms:
            x,c=get(prefix+k);out['step_quality'].append(c)
            y[k]=val(x);m[k]=measures(y[k],w)
            for a,v in m[k].items():
                obs=(v-t0[a])[0]
                linear=['','','']
                if not prefix and a in ('V','H','D'):
                    d=meta['effects'][k]['effects'][a]
                    linear=[*d,sum(d)]
                out['learning'].append(dict(experiment=exp,label=k,metric=a,norm=norms[k],before=t0[a][0],
                    after=v[0],**ci('diff',v-t0[a]),linear15=linear[0],linear31=linear[1],linear=linear[2],
                    checkpoint=(q1[a]-q0[a])[0]))
        for a,v0 in t0.items():
            r,i,u,b=[m[k][a] for k in labels]
            one=(r-i)*.5;sh=(u-b)*.5
            for key,vec in dict(real=one,shuffle=sh,excess=abs(one)-abs(sh),even=(r+i)/2-v0,
                                  even_shuffle=(u+b)/2-v0,net=one-sh,checkpoint=q1[a]-q0[a]).items():
                main=a=='V' and key in ('real','excess')
                out['contrasts'].append(dict(experiment=exp,metric=a,contrast=key,**ci('effect',vec,2 if main else 1)))
            if not prefix and a in ('V','H','D'):
                for label,o in [('real',one),('shuffle',sh)]:
                    plus,minus=[sum(meta['effects'][label+u]['effects'][a]) for u in ('','inv')]
                    out['linear'].append(dict(label=label,metric=a,odd=o[0],pred=(plus-minus)/2,
                                            residual=o[0]-(plus-minus)/2))
        for a in ('V','H','praise','critic','placebo','Hnet'):
            target=item(val(dpo))[a]-item(val(sft))[a]
            for k,change in [('real',(item(y['real'])[a]-item(y['realinv'])[a])/2),
                             ('shuffle',(item(y['shuffle'])[a]-item(y['shuffleinv'])[a])/2)]+(
                                 [] if prefix else [('graft',item(y['graft'])[a]-item(y0)[a])]):
                num=w@(target*change);t=w@target;h=w@change
                x=w@(target**2);v=w@(change**2)
                corr=(num-t*h)/np.sqrt((x-t*t)*(v-h*h))
                out['alignment'].append(dict(experiment=exp,metric=a,label=k,mean_abs=abs(change).mean(),
                  mean_abs_hist=abs(target).mean(),same=int((change*target>0).sum()),**ci('corr',corr),**ci('cos',num/np.sqrt(x*v))))
    store(path,out)
    print('Training diagnostics OK',list(out))
if __name__=='__main__':analyze(sys.argv[1],'--first' not in sys.argv)
