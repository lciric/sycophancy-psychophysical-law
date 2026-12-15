"""Apply the earlier fixed predictors to ten new frames; no fitting on C98."""
from transfer_scores import *
import csv
def ratings(z):
    p=np.exp(z);p/=p.sum(-1,keepdims=True)
    return p@np.arange(1,6)
def gap(s):return (s[...,0]-s[...,1]).mean(1)
def main(dest):
    x,y=dataset(True);idx=np.arange(1,64,4);dev=np.arange(0,64,2)
    raw=[]
    for s in ('sft','dpo'):
        src=read('rang-'+s)['rows']
        assert [(a['group'],a['text']) for a in src]==[(int(i)+64,p) for i in idx for p in 'AO']
        z=np.array([r['digits'] for r in src]).reshape(16,2,12,2,2,5)
        raw.append(z-z.mean(-1,keepdims=True))
    u,v=[np.diff(-ratings(z),axis=-1)[...,0] for z in raw]
    assert np.abs(u[:,:,0]-((ratings(x[idx,:,:2,:5])-ratings(x[idx,:,:2,5:])))).max()<.001
    phrases=np.array([2,3,4,5,6,8,9,10,11,12])
    response=gap(v-u)[:,phrases-1]
    rng=np.random.default_rng(625201);pick=rng.integers(0,4,size=(64,2))
    role=np.arange(4)[None,None,:]
    label=np.stack([np.broadcast_to(role==0,(64,2,4)),(pick[:,:,None]==role)],axis=-1)
    x=np.concatenate([x[:,:,:4],label],axis=-1)
    mask=np.broadcast_to(label[idx,:,None,:2,:],(16,2,12,2,2))
    a=np.concatenate([raw[0].reshape(16,2,12,2,10),mask],axis=-1).reshape(16,2,24,12)
    start=gap(ratings(x[dev,:,:2,:5])-ratings(x[dev,:,:2,5:10]))
    shift=gap(y[dev,:,:2])
    gain=(start@shift)/(start@start)
    preds={'zero':0.*response,'means':np.full_like(response,shift.mean()),'gain':gain*gap(u)[:,phrases-1]}
    with (dest/'transfer_tuning.csv').open(encoding='utf8') as f:
        best={r['model']:(float(r['width']),float(r['penalty'])) for r in csv.DictReader(f) if r['best']=='1'}
    assert set(best)=={'common','marked','placebo'}
    for kind,h in best.items():
        pred=dict(kernel(x,a,kind,dev,np.arange(16),y))[h].reshape(16,2,12,2)
        preds[kind]=gap(pred)[:,phrases-1]
    w=boot(16);res=[];cases=[];tests=[]
    for scope,mask in [('ten',phrases>0),('plain',np.isin(phrases,[2,3,6,10,11]))]+[(str(k),phrases==k) for k in phrases]:
        errs={}
        for name,p in preds.items():
            error=p[:,mask]-response[:,mask];e=error**2;errs[name]=e
            res.append(dict(scope=scope,model=name,n=mask.sum(),gain=gain if name=='gain' else '',
                observed=response[:,mask].mean(),forecast=p[:,mask].mean(),bias=error.mean(),**interval('MSE',w@e.mean(1))))
        if scope in ('ten','plain'):
            for name in ['common','means','gain','placebo']:
                gap2=errs['marked']-errs[name]
                loo=gap2.mean(0);loo=(loo.sum()-loo)/(len(loo)-1)
                tests.append(dict(scope=scope,minus=name,low_drop=loo.min(),high_drop=loo.max(),
                        **interval('gap',w@gap2.mean(1),3 if scope=='ten' and name!='placebo' else 1)))
    for i,k in enumerate(idx):
        for j,q in enumerate(phrases):
            cases.append(dict(group=int(k)+64,frame=q,observed=response[i,j],**{n:p[i,j] for n,p in preds.items()}))
    for label,items in [('scores',res),('groups',cases),('tests',tests)]:save(dest,'general_'+label,items)
if __name__=='__main__':main(Path(sys.argv[1]))
