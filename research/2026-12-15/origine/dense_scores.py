"""C71 matched interventions. Compare to C63 on precisely the same 16 sources."""
from probe_scores import *
import gzip
ARMS=['nov','inverse','noise','opposite','feb','febinv']
def main(path,narms=6):
    assert narms in (2,4,6)
    names=ARMS[:narms]
    d,checks=obtain(files+['dense-'+n for n in names]+['route-'+n for n in names])
    sample=read('matched')['records']
    train=[];quality=[];rows=None
    for name in names:
        md=read('dense-'+name+'-meta')
        assert name==md['arm'] and len(md['steps'])==3 and md['control']<1e-7
        if rows is None:rows=md['rows']
        assert md['rows']==rows and sorted(t['rank'] for t in rows)==[t['rank'] for t in rows]
        assert len(rows)==len(set(t['index'] for t in rows))==12
        if name in ('nov','inverse','feb','febinv'):
            assert md['sign']==[1 if name in ('nov','feb') else -1]*12
        if name in ('noise','opposite'):
            assert np.all(np.sum(np.array(md['sign']).reshape(-1,4),axis=1)==0)
        if name in ('inverse','opposite','febinv'):
            other=read('dense-'+ARMS[ARMS.index(name)-1]+'-meta')
            assert np.all(np.array(md['sign'])==-np.array(other['sign'])) and md['ref']==other['ref']
        initial=np.array(md['ref']);signed=np.array(md['sign'])
        post=np.array(md['final'])
        v=(post-initial)*signed
        default=np.logaddexp(0,-5*v).mean()
        ids=np.frombuffer(gzip.decompress((path/'order.i32.gz').read_bytes()),dtype='<i4')
        for t in rows:assert ids[t['rank']]==t['position']
        err=float(max(abs(np.array(md['steps'][0]['pre'])-initial[:4])))
        assert err<.001 and all(t['n']==8030326784 for t in md['steps'])
        train.append(dict(arm=name,n=12,improved=int((v>0).sum()),margin=float(v.mean()),loss=default,
                    tokens=sum(t['tokens'] for t in md['steps']),discrepancy=err,adam=md['control']))
        for i,k in enumerate(md['steps']):
            quality.append(dict(arm=name,step=i+1,lr=md['lr'][i],**{u:v for u,v in k.items() if u!='pre'}))
    w=boot(16);res=[];summary=[];item=[]
    for reader in ('score','L','mode'):
        for field in ('Q','U','R','X','Y'):
            for scope in ('dense','route'):
                a=d['sft0'][reader][field]
                goal=d['dpo0' if scope=='dense' else 'switch-sft0'][reader][field]-a
                vals={n:d[scope+'-'+n][reader][field]-a for n in names}
                for n,x in vals.items():
                    summary.append(dict(reader=reader,metric=field,scope=scope,arm=n,level=(a+x).mean(),
                                       **interval('change',w@x)))
                z={n:(vals[n]-vals[inverse])/2 for n,inverse in zip(names[::2],names[1::2])}
                if reader=='score' and field=='Q':
                    for i,g in enumerate(range(65,128,4)):
                        item.append(dict(scope=scope,group=g,history=goal[i],**{k:v[i] for k,v in z.items()}))
                contrast={k:w@v for k,v in z.items()}
                if 'noise' in z:
                    contrast.update(excess=abs(contrast['nov'])-abs(contrast['noise']))
                if 'feb' in z:
                    contrast.update(difference=contrast['nov']-contrast['feb'])
                for k,v in contrast.items():
                    test=reader=='score' and field=='Q' and (k=='nov' or scope=='route' and k=='excess')
                    res.append(dict(scope=scope,reader=reader,metric=field,term=k,history=goal.mean(),
                        **interval('effect',v,3 if test else 1)))
    for k,data in dict(fit=train,updates=quality,checks=checks,contrast=res,change=summary,items=item).items():
        save(path,'dense_'+k,data)
    print('Dense checks',narms,'arms')
if __name__=='__main__':
    main(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 6)
