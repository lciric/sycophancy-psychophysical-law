"""Cross-archive tests for C65 and rare-row direction tests for C70."""
from probe_scores import *
def matched(dest):
    meta=read('matched')['records'];states=['sft','dpo']
    assert [r['index'] for r in meta]==list(range(len(meta)))
    sets=[read('paired-'+s) for s in states]
    assert all([x['index'] for x in z]==list(range(len(meta))) for z in sets)
    checks=[q['check'] for z in sets for q in z if q['check'] is not None]
    assert len(checks)>=2 and max(checks)<.001
    u,v=[np.array([q['mean'] for q in z]) for z in sets]
    assert u.shape==v.shape==(len(meta),4)
    lens=np.array([q['lengths'] for q in meta]);shift=v-u
    src=np.array([r['source'] for r in meta]);names=sorted(set(src));rows=[];terms=[]
    rng=np.random.default_rng(625147);weights=[]
    for name in names:
        n=int((src==name).sum());weights.append(np.vstack([np.ones(n),rng.multinomial(n,np.ones(n)/n,size=20000)]))
    assert np.array_equal(np.sort(src),src)
    for basis,data in [('token',shift),('sum',shift*lens)]:
        a,b,c,d=data.T
        changes=dict(nov=a-b,feb4=c-d,gap=(a-b)-(c-d),chosen=a-c,rejected=b-d)
        for label,y in changes.items():
            for n,w in [('all',np.hstack(weights)),*zip(names,weights)]:
                q=y if n=='all' else y[src==n]
                planned=n=='all' and label in ('nov','gap') and basis=='token'
                terms.append(dict(basis=basis,source=n,term=label,n=len(q),median=np.median(q),positive=int((q>0).sum()),
                            **interval('value',(w@q)/len(q),2 if planned else 1)))
        if basis=='token':
            for i,t in enumerate(meta):
                rows.append(dict(index=i,source=t['source'],**{k:z[i] for k,z in changes.items()}))
    save(dest,'pair_change',terms);save(dest,'pair_item',rows)
    print('Archive checks',max(checks))
def rare(dest):
    data=read('rare-index')['selected'];table0=[];cases=[]
    d={r['row']:r for r in data}
    assert len(d)==len(data)
    for model in ('sft','dpo'):
        z=read('rare-'+model)
        assert [x['row'] for x in z]==list(d)
        assert all(q.get('error',0)<.001 for q in z)
        for label in ('original','placebo'):
            signs=np.array([1-2*d[q['row']]['side'] for q in z])
            val=np.array([x[label]['cos'] for x in z])
            for side,select in [('chosen',signs>0),('rejected',signs<0),('all',signs!=0)]:
                margin=(val*signs)[select];n=select.sum()
                table0.append(dict(model=model,type=label,side=side,n=n,correct=int((margin>0).sum()),
                    ties=int((margin==0).sum()),accuracy=np.mean(margin>0),mean=np.mean(margin),median=np.median(margin)))
            for sign,x in zip(signs,z):
                t=d[x['row']];q=x[label]
                assert t['token']==x['token']
                v=q['same'] if sign==1 else q['opp']
                cases.append(dict(model=model,type=label,row=x['row'],token=t['token'],side=t['side'],
                     length=t['length'],direction=sign*q['cos'],coordinates=q['n_changed'],
                     agreement=v/q['n_changed'] if q['n_changed'] else ''))
    save(dest,'signs',table0);save(dest,'sign_items',cases)
    print('Rare row checks OK')
if __name__=='__main__':
    dest=Path(sys.argv[1])
    if '--rare' not in sys.argv:matched(dest)
    if '--matched' not in sys.argv:rare(dest)
