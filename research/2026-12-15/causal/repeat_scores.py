"""C24 replication analysis. Primary scores use unconditional path probabilities, then condition."""
from space_scores import normalized
from estimates import *
forms=['raw','few','reverse','other']
arms=['E','C']+[k+p for k in 'URXY' for p in '+-']
def load_rep(s,out):
    info=j('repeat-'+s+'-meta.json')
    assert all(info[k]==j('repeat-base-meta.json')[k] for k in ('keys','inputs','ids','forms','arms','space','items'))
    orig=j('space-'+s+'-meta.json')
    assert all(info[k]==orig[k] for k in ('ids','space','items','model','revision'))
    assert info['keys']==[[f,p,k] for f in forms for p in 'AO' for k in arms]
    assert len(info['checks'])==16 and len(info['inputs'])==64
    err=max(q['max_abs'] for q in info['checks']);assert err<.01
    r=[a for b in range(4) for a in jl('repeat-'+s+'-'+str(b)+'.jsonl')]
    assert [a[0] for a in r]==list(range(64))
    def arr(k,*shape):
        v=np.array([a[k] for a in r]).reshape(64,4,2,10,*shape)
        assert np.isfinite(v).all()
        return v
    z,m,p,top=arr(1,2,5),arr(2,2),arr(3),arr(4,2)
    assert (p+m[...,0]).max()<1.0001 and m.min()>0 and m.max()<=1.0001
    dist=normalized(z)*m[...,None]
    prob=dist[...,0,:]+dist[...,1,:]*p[...,None]
    mass=prob.sum(-1)
    assert mass.min()>0 and mass.max()<=1.0001
    for i,f in enumerate(forms):
        for k,b in enumerate(arms):
            u=mass[:,i,:,k];a=top[:,i,:,k]
            out['repeat_checks'].append(dict(model=s,form=f,arm=b,n=u.size,err=err,
               min_mass=u.min(),mass=u.mean(),below=int((u<.5).sum()),first_space=int((a[:,:,0]==220).sum()),
               outside_after=int((~np.isin(a[:,:,1],info['ids'])).sum())))
    return np.log(prob),mass
def directions(y):
    d=y[:,:,:,::2]-y[:,:,:,1::2]
    q=dict(zip(['EC','U','R','X','Y'],d.mean(axis=2).transpose(2,0,1)))
    u,r,x,t=[q[k] for k in 'URXY']
    q.update(user_object=u-x,other_object=r-t,specific=(u-r)-(x-t),source=u-r,
             off=(x+t)/2,relevance=(u-x+r-t)/2)
    return q
def main(path):
    out=defaultdict(list)
    old=base.parent.parent/'2026-12-14'/'corpus'/'index.json'
    if not old.exists():old=base.parent/'corpus'/'index.json'
    ix=json.loads(old.read_bytes())
    for k in ('A','O'):
        assert not {r[k] for r in ix[:64]}&{r[q] for r in ix[64:] for q in 'AO'}
    (a,m),(b,n)=[load_rep(s,out) for s in ('base','final')]
    w=weights(64)
    for T in (1,0,.3,2):
        u,v=directions(val(a,T)),directions(val(b,T))
        for key in u:
            r=u[key];s=v[key]
            if T!=1:
                out['repeat_readers'].append(dict(T=T,metric=key,**dict(zip(forms,(s-r).mean(0)))))
                continue
            d=w@(s-r);start=w@r;end=w@s
            for i,f in enumerate(forms):
                ok=min(int((z[:,i,:,:2 if key=='EC' else 10]<.5).mean()<=.1) for z in [m,n])
                est=d[:,i]
                out['repeat_change'].append(dict(form=f,metric=key,passes=ok,base=start[0,i],final=end[0,i],
                    **ci('delta',est,2 if key=='EC' and i<2 else 1),positive=int((s[:,i]>r[:,i]).sum())))
                if i!=0:
                    out['repeat_interaction'].append(dict(form=f,metric=key,**ci('interaction',est-d[:,0]),
                        **ci('vs_few',est-d[:,1])))
    store(path,out)
    print('Replication checks OK, no exact A/O overlap')
if __name__=='__main__':main(sys.argv[1])
