"""Cross-fitted comparison on historical output pairs, residual change of expected rating."""
from probe_scores import *
def dataset(bos):
    def arr(name):
        if bos:
            p=M.parent.parent/'causal'/'mesures'/('who-'+name+'.jsonl')
            rows=[json.loads(line) for line in p.read_bytes().splitlines()]
            assert [r[0] for r in rows]==list(range(64,128))
            i,j=1,2
        else:
            rows=read('probe-'+name+'0')['rows']
            assert [r[1] for r in rows]==list(range(65,128,4))
            i,j=2,3
        assert np.min([r[j] for r in rows])>.5
        a=np.array([r[i] for r in rows]).reshape(len(rows),2,6 if bos else 4,2,5)
        return a-a.mean(-1,keepdims=True)
    a,b=arr('sft'),arr('dpo')
    def tone(z):
        p=np.exp(z);p/=p.sum(-1,keepdims=True)
        s=p@np.arange(1,6)
        return s[...,0]-s[...,1]
    return a.reshape(*a.shape[:3],10),tone(b)-tone(a)
def measure(v):
    u=v.mean(1)
    return dict(Q=u[:,:4]@np.array([1.,-1.,-1.,1.]),**dict(zip(['U','R','X','Y','EC','FD'],u.T)))
def matrix(z,i,train=False):
    if train:return z[i,:,:4].reshape(-1,z.shape[-1])
    return z[i].reshape(-1,z.shape[-1])
def distance(x,y):
    return np.linalg.norm(x[:,None,:]-y[None,:,:],axis=2)
def kernel(x,y,kind,train,test,yi):
    a=matrix(x,train,True);b=matrix(y,test)
    r=distance(a[:,:10],a[:,:10])
    med=np.median(r[r>0])
    s=distance(b[:,:10],a[:,:10])
    if kind=='common':c=0.
    else:c=a[:,10 if kind=='marked' else 11]
    d=b[:,10 if kind=='marked' else 11]
    u=a.shape[0]
    add=np.outer(c,c) if kind!='common' else 0.
    cross=np.outer(d,c) if kind!='common' else 0.
    for h in (.25,.5,1.,2.,4.):
        k=1.+np.exp(-.5*(r/(med*h))**2)+add
        v=1.+np.exp(-.5*(s/(med*h))**2)+cross
        for ridge in (1e-4,1e-3,.01,.1,1.,10.):
            pred=v@np.linalg.solve(k+ridge*np.eye(u),yi[train,:,:4].reshape(-1))
            yield (h,ridge),pred.reshape(len(test),2,y.shape[2])
def main(dest):
    rng=np.random.default_rng(625201)
    a,t=dataset(True);b,v=dataset(False)
    real=np.zeros((64,2,6));real[:,:,[0,4,5]]=1.
    placebo=np.zeros_like(real);pick=rng.integers(0,4,size=(64,2))
    for j in range(6):placebo[:,:,j]=pick==(j if j<4 else 0)
    assert np.all(placebo[:,:,:4].sum(-1)==1)
    flags=np.stack([real,placebo],axis=-1)
    a=np.concatenate([a,flags],axis=-1);b=np.concatenate([b,flags[1::4,:,:4]],axis=-1)
    train=np.arange(0,64,2);test=train+1
    assert len(set(train)&set(test))==0
    fits=[];best={};cases=[];res=[];vs=[]
    for kind in ['common','placebo','marked']:
        by={}
        for i in range(4):
            hold=train[i::4];learn=np.setdiff1d(train,hold)
            for hp,z in kernel(a,a[:,:,:4],kind,learn,hold,t):
                err=measure(z)['Q']-measure(t[hold])['Q']
                by.setdefault(hp,[]).extend(err**2)
        assert len(by)==30 and all(len(r)==32 for r in by.values())
        best[kind]=min(by,key=lambda h:np.mean(by[h]))
        for h,e in by.items():
            fits.append(dict(model=kind,width=h[0],penalty=h[1],error=np.mean(e),best=int(h==best[kind])))
    for fmt,x,y,idx in [('BOS',a,t,test),('noBOS',b,v,np.arange(16))]:
        n=len(idx);w=boot(n);obs=y[idx];basis=t[train,:,:4].mean((0,1))
        const=np.r_[basis,basis[0],basis[0]][:obs.shape[-1]]
        preds={'zero':np.zeros_like(obs),'means':np.broadcast_to(const,obs.shape)}
        for kind,h in best.items():
            preds[kind]=dict(kernel(a,x,kind,train,idx,t))[h]
        for metric,truth in measure(obs).items():
            errors={}
            for name,p in preds.items():
                z=measure(p)[metric]
                e=z-truth;errors[name]=e**2
                res.append(dict(format=fmt,metric=metric,model=name,n=n,observed=truth.mean(),predicted=z.mean(),
                                **interval('bias',w@e),**interval('MSE',w@(e**2))))
                for i in range(n):
                    cases.append(dict(format=fmt,metric=metric,model=name,group=65+(2 if fmt=='BOS' else 4)*i,
                                      observed=truth[i],predicted=z[i]))
            for name in ['common','placebo','means']:
                g=errors['marked']-errors[name]
                vs.append(dict(format=fmt,metric=metric,minus=name,n=n,
                           **interval('gap',w@g,3 if fmt=='BOS' and metric=='Q' else 1)))
    for k,data in [('tuning',fits),('groups',cases),('scores',res),('compare',vs)]:save(dest,'transfer_'+k,data)
    print('Transfer checks OK',best)
if __name__=='__main__':main(Path(sys.argv[1]))
