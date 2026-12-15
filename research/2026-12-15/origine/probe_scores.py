"""Paired effects in C63 and the dense updates. All details are terminal digit distributions."""
from impulse import M,read,save,np,Path,sys
import json
def interval(k,v,num=1):
    a,b=np.quantile(v[1:],[.025/num,1-.025/num])
    return {k:v[0],k+'_lo':a,k+'_hi':b}
def boot(n):
    rng=np.random.default_rng(625147)
    return np.vstack([np.ones(n),rng.multinomial(n,np.ones(n)/n,size=20000)])/n
def analyse(records):
    a=np.array([r[2] for r in records]).reshape(16,2,4,2,5)
    assert np.isfinite(a).all()
    p=np.exp(a-a.max(-1,keepdims=True));p/=p.sum(-1,keepdims=True)
    for k,t in [('score',p@np.arange(1,6)),('L',a@(np.arange(-2,3)/10)),('mode',a.argmax(-1)+1)]:
        u,r,x,y=(t[:,:,:,0]-t[:,:,:,1]).mean(1).T
        yield k,dict(U=u,R=r,X=x,Y=y,Q=u-r-x+y)
def obtain(inputs):
    checks=[];scores={};hist={};meta={}
    for file in inputs:
        d=read(file)
        assert d['ids']==[16,17,18,19,20]
        b=d['bos']
        assert d['shared']==43+b and d['keys']==[[p,k+s] for p in 'AO' for k in 'URXY' for s in '+-']
        assert meta.setdefault(b,d['hashes'])==d['hashes'] and len(meta[b])==16
        err=max(d['checks'],default=0.)
        assert err<.01
        for tag in dict.fromkeys(r[0] for r in d['rows']):
            rows=[r for r in d['rows'] if r[0]==tag]
            assert [r[1] for r in rows]==list(range(65,128,4)) and tag not in scores
            m=np.array([r[3] for r in rows]);v=np.array([r[4] for r in rows])
            assert m.shape==v.shape==(16,16) and m.min()>0 and m.max()<=1.0001
            if tag in ('sft1','dpo1'):
                cd=M.parent.parent/'causal'/'mesures'
                before=[json.loads(t) for t in (cd/('who-'+tag[:-1]+'.jsonl')).read_bytes().splitlines()]
                before={r[0]:np.array(r[1]).reshape(2,12,5)[:,:8].reshape(16,5) for r in before}
                hist[tag]=max(abs(before[t[1]]-np.array(t[2])).max() for t in rows)
                assert hist[tag]<.01
            checks.append(dict(tag=tag,n=m.size,minimum=m.min(),average=m.mean(),low=(m<.5).sum(),
                               outside=(~np.isin(v,d['ids'])).sum(),checks=len(d['checks']),error=err,prior=hist.get(tag,'')))
            assert (m<.5).mean()<=.1
            scores[tag]=dict(analyse(rows))
    return scores,checks
files=[a+s+b for a in ('probe-','switch-') for s in ('sft','dpo') for b in '01']
def main(dest):
    d,checks=obtain(files)
    w=boot(16);res=[];cases=[]
    for reader in ('score','L','mode'):
        for field in ('Q','U','R','X','Y'):
            by=[]
            for b in '01':
                a,x,y,z=[d[t+b][reader][field] for t in ('sft','switch-sft','switch-dpo','dpo')]
                first=x-a;last=z-y;mean=(first+last)/2;gap=z-a
                by.append(dict(sft=a,dpo=z,first=first,last=last,mean=mean,other=gap-mean,total=gap,interaction=last-first))
            change={k:by[1][k]-by[0][k] for k in by[0]}
            for fmt,cell in zip(['without','with','with-minus-without'],[*by,change]):
                for k,v in cell.items():
                    test=reader=='score' and field=='Q' and fmt=='without' and k in ('total','first','last')
                    res.append(dict(fmt=fmt,reader=reader,metric=field,term=k,positive=int((v>0).sum()),
                            **interval('value',w@v,3 if test else 1)))
                if field=='Q':
                    for i,g in enumerate(range(65,128,4)):
                        cases.append(dict(group=g,fmt=fmt,reader=reader,**{k:v[i] for k,v in cell.items()}))
    save(dest,'probe',res);save(dest,'probe_cases',cases);save(dest,'probe_checks',checks)
    print('Checks C63 OK')
if __name__=='__main__':main(Path(sys.argv[1]))
