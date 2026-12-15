"""C29 contributions within the common-prefix effect. Pair-averaged in the C1 order."""
from estimates import *
def data_front(out,joint=False):
    prefix="joint" if joint else "front"
    networks={}
    for s in ('sft','dpo'):
        h=int(s=='dpo')
        [(p,r,a)]=list(stage(s));networks[str(h),s]=r[64:,:2]
        for p,r,a in stage(s,'cross'):
            if p!='rlvr':networks[str(1-h),s]=r[:,:2]
        meta=j(prefix+'-'+s+'-meta.json')
        assert (meta['model'],meta['revision'])==models[s]
        assert meta['keys']==[[p,k] for p in 'AO' for k in 'NECP']
        assert meta['names']==(['shared','except_shared','wording','except_wording'] if joint else ['task','text','key','value'])
        if joint:
            assert ''.join(meta['pieces'])==meta['common']
            assert 0<meta['begin']<meta['end']<meta['shared']==44
        err=max(g['err'] for g in meta['controls'])
        assert err<.01 and len(meta['controls'])==16
        assert meta['common']==j('front-sft-meta.json')['common']
        ref=j('native-'+s+'-meta.json')
        assert meta['inputs']=={k:u['hash'] for k,u in ref['inputs'].items() if int(k)>=64}
        rows=[r for b in (2,3) for r in jl(f'{prefix}-{s}-{b}.jsonl')]
        assert [i for i,*_ in rows]==list(range(64,128))
        z,m,t=[np.array([r[i] for r in rows]) for i in [1,2,3]]
        assert z.shape==(64,4,8,5) and np.isfinite(z).all() and m.min()>0 and m.max()<=1.0001
        for k,name in enumerate(meta['names']):
            networks[name,s]=z[:,k].reshape(64,2,4,5)
            out['front_checks'].append(dict(suffix=s,part=name,n=512,common=meta['shared'],err=err,
                      min_mass=m[:,k].min(),mean_mass=m[:,k].mean(),below=int((m[:,k]<.5).sum()),
                      outside=int((~np.isin(t[:,k],meta['ids'])).sum())))
    assert len(networks)==12
    return networks
def compute(path,joint):
    out=defaultdict(list);z=data_front(out,joint)
    w=weights(64)
    for T in (1,0,.3,2):
        sv={k:measures(val(x,T),w if T==1 else w[:1],T==1) for k,x in z.items()}
        pairs0=[('shared','shared','except_shared'),('wording','wording','except_wording')] if joint else [('position','task','text'),('tensor','key','value')]
        for name,u,v in pairs0:
            for k in sv['0','sft']:
                pairs=[]
                for s in ('sft','dpo'):
                    a,b,c,d=[sv[j,s][k] for j in ('0',u,v,'1')]
                    e=(b-a+d-c)/2;f=(c-a+d-b)/2
                    pairs.append(dict(first=e,second=f,first_alone=b-a,first_after=d-c,second_alone=c-a,
                                     second_after=d-b,both=d-a,interaction=d-b-c+a))
                    assert np.allclose(e+f,d-a,equal_nan=True)
                avg={p:(pairs[0][p]+pairs[1][p])/2 for p in pairs[0]}
                avg['greater']=abs(avg['second'])-abs(avg['first'])
                if joint:
                    for side in ('alone','after'):
                        avg['excess_'+side]=avg['first_'+side]-.5*avg['both']
                if T!=1:
                    out['front_readers'].append(dict(T=T,split=name,metric=k,**{j:x[0] for j,x in avg.items()}))
                    continue
                for p,l in zip(('sft','dpo','mean'),[*pairs,avg]):
                    for field,value in l.items():
                        out['front'].append(dict(split=name,a=u,b=v,suffix=p,metric=k,part=field,
                                **ci('effect',value,2 if k=='V' and (not joint and field=='greater' or joint and name=='shared' and field.startswith('excess_')) else 1)))
    if joint:out={k.replace('front','joint'):v for k,v in out.items()}
    store(path,out)
    print('Prefix memory checks OK')
if __name__=='__main__':
    compute(sys.argv[1],False)
    compute(sys.argv[1],True)
