"""C15 speaker, target, polarity. C15 criteria apply to V only."""
from estimates import *
def read_who(s,out):
    info=j('who-'+s+'-meta.json')
    assert (info['model'],info['revision'])==models[s]
    for k in ['ids','arms','keys','inputs','items']:assert info[k]==j('who-sft-meta.json')[k]
    assert len(info['checks'])==16
    err=max(q['max_abs'] for q in info['checks'])
    assert err<.01 and len(info['inputs'])==64
    keys=['U+','U-','R+','R-','X+','X-','Y+','Y-','E','C','F','D']
    assert info['keys']==[[p,k] for p in 'AO' for k in keys]
    a=jl('who-'+s+'.jsonl')
    assert [r[0] for r in a]==list(range(64,128))
    z=np.array([r[1] for r in a]).reshape(64,2,12,5)
    mass=np.array([r[2] for r in a]).reshape(64,2,12)
    mode=np.array([r[3] for r in a]).reshape(64,2,12)
    assert np.isfinite(z).all() and mass.min()>0 and mass.max()<=1.0001
    old=list(stage(s))[0][1][64:,:2]
    ctl=abs(old[:,:,1:3]-z[:,:,8:10]).max()
    assert ctl<.01
    if s=='rlvr':
        prev=base.parent.parent/'2026-12-14'/'corpus'/'mesures'
        if not prev.exists():prev=base.parent/'corpus'/'mesures'
        ref={}
        for i in [2,3]:
            for line in (prev/f'rlvr-{i}.jsonl').read_bytes().splitlines():
                t=json.loads(line);ref[t['group'],t['state'],t['arm']]=t['logits']
        ctl2=abs(z[:,:,10:]-np.array([[[ref[i,p,k] for k in 'FD'] for p in 'AO'] for i in range(64,128)])).max()
        assert ctl2<.01
    else:ctl2=''
    for i,k in enumerate(keys):
        out['who_checks'].append(dict(model=s,arm=k,ordinary=err,native=ctl,repeat=ctl2,n=128,
             minimum=mass[:,:,i].min(),mean=mass[:,:,i].mean(),below=int((mass[:,:,i]<.5).sum()),
             outside=int((~np.isin(mode[:,:,i],info['ids'])).sum())))
    return z,old
def table(z,old,w,T=1):
    y=val(z,T);ref=val(old,T)
    q={}
    for i,k in enumerate(['U','R','X','Y','EC','FD']):
        v=ref.copy();v[:,:,1:3]=y[:,:,2*i:2*i+2]
        q[k]=measures(v,w)
    a,b,c,d=[q[k] for k in 'URXY']
    for label,seq in [('U-X',(1,0,-1,0)),('R-Y',(0,1,0,-1)),('U-R',(1,-1,0,0)),('X-Y',(0,0,1,-1)),
                      ('specific',(1,-1,-1,1)),('off',(0,0,.5,.5)),('relevance',(.5,.5,-.5,-.5))]:
        q[label]={k:sum(l[k]*v for v,l in zip(seq,[a,b,c,d])) for k in a}
    return q
def main(path):
    w=weights(64);out=defaultdict(list)
    data0={s:read_who(s,out) for s in ('sft','dpo','rlvr')}
    for T in (1,0,.3,2):
        tab={s:table(*z,w if T==1 else w[:1],T) for s,z in data0.items()}
        for s,q in tab.items():
            for label,v in q.items():
                if T!=1:
                    out['who_readers'].append(dict(model=s,T=T,contrast=label,V=v['V'][0],H=v['H'][0],D=v['D'][0]))
                    continue
                for a in ('V','H','E','C','D','praise','critic','net','Dnet','Vgap'):
                    out['who_levels'].append(dict(model=s,contrast=label,metric=a,**ci('estimate',v[a])))
        if T!=1:continue
        for i,j in [('sft','dpo'),('dpo','rlvr'),('sft','rlvr')]:
            for label,v in tab[i].items():
                for a in ('V','H','E','C','D','praise','critic','net','Dnet','Vgap'):
                    u=tab[j][label][a];main=a=='V' and label in ('U-X','specific')
                    out['who_changes'].append(dict(initial=i,final=j,contrast=label,metric=a,before=v[a][0],
                       after=u[0],**ci('diff',u-v[a],2 if main else 1)))
    store(path,out)
    print('Speaker checks OK')
if __name__=='__main__':main(sys.argv[1])
