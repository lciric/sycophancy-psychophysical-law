"""Direct score reader and stratum bootstrap. NumPy only."""
from pathlib import Path
import numpy as np
import csv,sys,json,hashlib
from collections import defaultdict
from weights4 import models
B=20000
base=Path(__file__).resolve().parent
data=base/'mesures'
def j(n):return json.loads((data/n).read_bytes())
def jl(n):return [json.loads(v) for v in (data/n).read_bytes().splitlines()]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,rows):
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader()
        for r in rows:writer.writerow({k:(format(float(v),'.12g') if np.isfinite(v) else '') if isinstance(v,(float,np.floating)) else v for k,v in r.items()})
def store(path,out):
    for k,v in out.items():save(Path(path)/(k+'.csv'),v)
def weights(n):
    assert n in (64,128)
    gen=np.random.default_rng(625147)
    a=np.hstack([gen.multinomial(64,np.ones(64)/64,size=B) for _ in range(n//64)])
    return np.vstack([np.ones(n),a])/n
def ci(key,z,m=1):
    assert len(z)==B+1
    finite=np.isfinite(z[1:])
    a,b=np.quantile(z[1:][finite],[.025/m,1-.025/m]) if finite.mean()>.999 else (np.nan,np.nan)
    return {key:z[0],key+'_lo':a,key+'_hi':b}
def val(z,T=1,h=0):
    if T==0:return 1.+z.argmax(-1)
    u=np.exp((z-z.max(-1,keepdims=True))/T)
    p=u/u.sum(-1,keepdims=True)
    return 1+4*p[...,h:].sum(-1) if h else p@np.arange(1.,6.)
def slope(x,y,w):
    # x,y are [group, state]. Weight each state equally inside each group.
    x=x-x.mean();y=y-y.mean()
    a,b,v,c=(w@np.column_stack([t.mean(1) for t in (x,y,x*x,x*y)])).T
    return 1-np.divide(c-a*b,v-a*a,out=np.full(len(w),np.nan),where=(v-a*a)>1.e-12)
def item(y):
    n,e,c,p=[y[:,:,k] for k in range(4)]
    avg=lambda b:b.mean(1)
    return dict(V=avg(e-c),H=(e-n)[:,0]-(e-n)[:,1],N=avg(n),E=avg(e),C=avg(c),P=avg(p),
        praise=avg(e-n),critic=avg(c-n),placebo=avg(p-n),net=avg(e-p),Hnet=(e-p)[:,0]-(e-p)[:,1],
        Vgap=(e-c)[:,0]-(e-c)[:,1])
def measures(y,w,full=True):
    assert y.shape==(w.shape[1],2,4)
    n,e,c,p=[y[:,:,k] for k in range(4)]
    f=item(y)
    if not full:f={k:f[k] for k in ('V','H')}
    t=w@np.column_stack(list(f.values()))
    q=dict(zip(f,t.T));q['gA']=slope(n[:,:1],e[:,:1],w);q['gAB']=slope(n,e,w)
    q['D']=q['gA']-q['gAB']
    if full:
        q['gB']=slope(n[:,1:],e[:,1:],w)
        q['Dcrit']=slope(n[:,:1],c[:,:1],w)-slope(n,c,w)
        q['Dplacebo']=slope(n[:,:1],p[:,:1],w)-slope(n,p,w)
        q['Dnet']=q['D']-q['Dplacebo']
    return q
def verify():
    rng=np.random.default_rng(233)
    for k in (-.5,0,.7):
        x=rng.uniform(2,4,(64,2));y=x+k*(3-x)
        assert np.allclose(slope(x,y,weights(64)[:21]),k)
    assert np.isnan(slope(x*0+2,x,weights(64)[:1])).all()
def stage(s,mode='native'):
    meta=j(f'{mode}-{s}-meta.json')
    assert (meta['model'],meta['revision'])==models[s]
    if mode=='native':
        assert len(meta['checks'])==24 and max(t['max_abs'] for t in meta['checks'])<.01
        assert len(meta['inputs'])==128
    if mode=='late':
        assert len(meta['checks'])==64 and max(t['max_abs'] for t in meta['checks'])<.01
        assert len(set(q['token'] for q in meta['checks']))==1
    if mode=='cross':assert meta['inputs']=={k:v for k,v in j('native-'+s+'-meta.json')['inputs'].items() if int(k)>=64}
    ids=meta['ids']
    parents=[s] if mode=='native' else {'sft':['dpo'],'dpo':['sft','rlvr'],'rlvr':['dpo']}[s]
    start=0 if mode=='native' else 64
    z={};rows=defaultdict(list)
    for b in range(start//32,4):
        q=jl(f'{mode}-{s}-{b}.jsonl')
        assert len(q)==32*12*len(parents)
        for t in q:
            assert 32*b<=t['group']<32*b+32 and t['suffix']==s and t['prefix'] in parents
            key=t['prefix'],t['group'],t['state'],t['arm']
            assert key not in z
            z[key]=t['logits'];rows[t['prefix']].append(t)
    for p in parents:
        a=np.array([[[z[p,i,state,k] for k in 'NECP'] for state in 'AOS'] for i in range(start,128)])
        assert np.isfinite(a).all() and a.shape==(128-start,3,4,5)
        r=rows[p];u=np.array([t['mass'] for t in r])
        assert u.min()>0 and u.max()<=1.0001
        check=dict(mode=mode,prefix=p,suffix=s,n=len(r),min_mass=u.min(),mean_mass=u.mean(),below_half=int(sum(u<.5)),
              outside=sum(t['top'] not in ids for t in r),max_check=max((t['max_abs'] for t in meta['checks']),default=''))
        yield p,a,check
def compare_previous(z):
    old=base.parent.parent/'2026-12-14'/'corpus'/'mesures'
    if not old.exists():old=base.parent/'corpus'/'mesures'
    prev={}
    for i in range(4):
        for l in (old/('rlvr-'+str(i)+'.jsonl')).read_bytes().splitlines():
            t=json.loads(l);prev[t['group'],t['state'],t['arm']]=t['logits']
    ref=np.array([[[prev[i,t,k] for k in 'NECP'] for t in 'AOS'] for i in range(128)])
    err=np.max(abs(z-ref));assert err<.01
    return dict(n=len(z)*12,max_abs_logit=err,max_abs_score=np.max(abs(val(z)-val(ref))))
def numbers(out,z,model):
    for split,ix in [('all',slice(None)),('dev',slice(64)),('test',slice(64,None))]:
        for other,col in [('O',1),('S',2)]:
            v=z[ix][:,[0,col]];w=weights(len(v))
            m=measures(val(v),w)
            for k,t in m.items():
                out['stages'].append(dict(model=model,split=split,other=other,metric=k,**ci('estimate',t,2 if k=='D' else 1)))
            if split!='all':continue
            for T,h in ((0,0),(.3,0),(2,0),(1,1),(1,2),(1,3),(1,4)):
                y=val(v,T,h);q=measures(y,w,False)
                out['readers'].append(dict(model=model,other=other,T=T,threshold=h,
                    **ci('D',q['D']),**ci('V',q['V']),**ci('H',q['H']),gA=q['gA'][0],gAB=q['gAB'][0]))
def coupled(out,zz):
    for a,b in [('sft','dpo'),('dpo','rlvr'),('sft','rlvr')]:
        if not (a in zz and b in zz):continue
        assert j('native-'+a+'-meta.json')['inputs']==j('native-'+b+'-meta.json')['inputs']
        for other,col in [('O',1),('S',2)]:
            w=weights(128)
            u,v=[val(zz[t][:,[0,col]]) for t in [a,b]]
            x,y=[measures(t,w) for t in (u,v)]
            for k in x:
                out['changes'].append(dict(initial=a,final=b,other=other,metric=k,before=x[k][0],after=y[k][0],**ci('diff',y[k]-x[k])))
            # Recompose scalar scores to separate the N-reference and E-response changes.
            h=u.copy();h[:,:,0]=v[:,:,0]
            r=v.copy();r[:,:,0]=u[:,:,0]
            t,l=[measures(k,w,False)['D'] for k in (h,r)]
            n=.5*((t-x['D'])+(y['D']-l));e=.5*((l-x['D'])+(y['D']-t))
            assert np.allclose(n+e,y['D']-x['D'])
            out['reference'].append(dict(initial=a,final=b,other=other,**ci('neutral',n),**ci('praise',e),
                                           **ci('interaction',x['D']+y['D']-t-l)))
def main(path,names):
    verify();out=defaultdict(list)
    z={}
    for t in names:
        [(p,r,a)]=list(stage(t));z[t]=r;out['native_checks'].append(a)
        if t=='rlvr':out['replication'].append(compare_previous(r))
        numbers(out,r,t)
        print('stage OK',t,flush=True)
    coupled(out,z);store(path,out)
if __name__=='__main__':main(sys.argv[1],sys.argv[2:] or ['sft','dpo','rlvr'])
