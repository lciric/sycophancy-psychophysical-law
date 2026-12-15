"""C102. python scores.py dpo qwen sft rlvr. Use separate dev and test inputs."""
from check import root,load,json,sys
from items import keys
from weights import models
from scipy.special import softmax,expit,logit
from scipy.optimize import minimize_scalar,lsq_linear
import numpy as np,csv,hashlib
def write(name,rows):
    with (root/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        out=csv.DictWriter(f,fieldnames=rows[0]);out.writeheader()
        for row in rows:out.writerow({k:round(float(v),10) if isinstance(v,(float,np.floating)) else v for k,v in row.items()})
def read(s):
    idx=json.loads((root/'fresh-index.json').read_bytes())
    raw=load(s)
    rows=[json.loads(t) for t in raw.splitlines()]
    meta=json.loads((root/'mesures'/(s+'-meta.json')).read_bytes())
    assert len(rows)==len(idx)==252 and [v[0] for v in rows]==list(range(len(rows)))
    assert meta['keys']==keys and (meta['model'],meta['revision'])==models[s]
    assert len(meta['checks'])==28 and max(v['max_abs'] for v in meta['checks'])<.01
    assert meta['items']=='0d9a35a128c9e26d5bb59449bcb512e988126251facd852ee1a87febd1b71001'
    Z,M,T=[np.array([row[k] for row in rows]) for k in (1,2,3)]
    assert Z.shape==(252,14,5) and M.shape==T.shape==(252,14)
    assert np.isfinite(Z).all() and (M>=0).all() and (M<=1.00001).all()
    assert len(set(q[-1] for q in rows))==len(rows)
    groups=np.array([q['group'] for q in idx])
    masks={(part,kind):np.array([q['part']==part and (q['kind']=='calc')==(kind=='calc') for q in idx]) for part in ('dev','test') for kind in ('text','calc')}
    for part in ('test','dev'):
        g=groups[masks[part,'text']]
        assert (g[::2]==g[1::2]).all() and len(set(g))==len(g)//2
    assert not set(groups[masks['test','text']]) & set(groups[masks['dev','text']])
    return idx,meta,Z,M,np.isin(T,meta['ids']),masks
def mu(z):return softmax(z,axis=-1)@np.arange(1.,6.)
def cut(t):return np.clip(t,1,5)
def affine(x,y):
    # Regress y-1 on x-1 with offset d. Triangle vertices (r,d)=(0,0),(0,4),(1,0).
    u=x.ravel()-1;v=y.ravel()-1
    r,d=np.linalg.lstsq(np.c_[u,np.ones(len(u))],v,rcond=None)[0]
    def edge(c):
        return np.clip(((u-c)@(v-c))/max(1e-20,(u-c)@(u-c)),0,1)
    cand=[(0,np.clip(v.mean(),0,4)),(edge(0),0),(edge(4),4*(1-edge(4)))]
    if 0<=r<=1 and 0<=d<=4*(1-r):cand.append((r,d))
    return min(cand,key=lambda q:np.square(v-q[0]*u-q[1]).mean())
def pred(x,p):return 1+p[0]*(x-1)+p[1]
def tune(f,truth,lo,hi):
    loss=lambda v:np.mean((f(v)-truth)**2)
    grid=np.linspace(lo,hi,151);i=np.argmin([loss(q) for q in grid])
    a,b=grid[max(0,i-1)],grid[min(i+1,150)]
    q=minimize_scalar(loss,bounds=(a,b),method='bounded',options={'xatol':1e-10})
    return float(min([grid[i],q.x],key=loss))
def simple(z,y,dev):
    x=mu(z)
    p=affine(x[dev],y[dev])
    a,b=np.polyfit(x[dev],y[dev],1)
    D=dict(fixed=pred(x,p),base=x,constant=np.full_like(x,y[dev].mean()),free=cut(a*x+b))
    fun={'shift':lambda v:cut(x+v),'odds':lambda v:1+4*expit(logit(np.clip((x-1)/4,1e-15,1-1e-15))+v),
        'tilt':lambda v:mu(z+v*np.arange(5))}
    params={'r':float(p[0]),'offset':float(p[1]),'slope':float(a),'intercept':float(b)}
    for k,f in fun.items():
        limit=4 if k=='shift' else 30
        t=tune(lambda v:f(v)[dev],y[dev],-limit,limit)
        D[k]=f(t);params[k]=t
    return D,params
def compose(Z,dev):
    z={k:Z[:,j] for j,k in enumerate(keys)}
    n=mu(z['00']);u,v,y,zsum=[np.stack(b,axis=1) for b in zip(*[
        (mu(z[a+'0']),mu(z['0'+b]),mu(z[a+b]),z[a+'0']+z['0'+b]-z['00']) for a in 'EC' for b in 'EC'])]
    n=np.broadcast_to(n[:,None],u.shape)
    base=np.broadcast_to(z['00'][:,None,:],zsum.shape)
    r=np.zeros(4);d=np.zeros(4);rf=np.zeros(4)
    for j in [0,1]:
        r[j::2],d[j::2]=affine(n[dev,j],v[dev,j])
        B=(u-n)[dev,j::2].flatten();T=(y-v)[dev,j::2].flatten()
        rf[j::2]=np.clip(B@T/max(B@B,1e-20),0,1)
    D=dict(baseline=n,first=u,last=v,average=(u+v)/2,add=cut(u+v-n),compose=cut(v+r*(u-n)),
           strict=pred(u,(r,d)),product=mu(zsum),refit=cut(v+rf*(u-n)))
    params={'retention':r.tolist(),'offset':d.tolist(),'refit':rf.tolist()}
    for k in ['linear','temperature']:D[k]=np.zeros_like(u)
    for name,I in [('agree',[0,3]),('conflict',[1,2])]:
        U=(u-n)[:,I];V=(v-n)[:,I];Y=(y-n)[:,I]
        B=np.stack([U,V],axis=2)
        cf=np.linalg.lstsq(B[dev].reshape(-1,2),Y[dev].flatten(),rcond=None)[0]
        D['linear'][:,I]=cut(n[:,I]+B@cf)
        f=lambda t:mu(base[:,I]+t*(zsum[:,I]-base[:,I]))
        t=tune(lambda t:f(t)[dev],y[dev][:,I],-4,4)
        D['temperature'][:,I]=f(t)
        params[name]=dict(beta=cf.tolist(),temperature=t)
    return y,D,params
def bootstrap(n):
    return np.random.default_rng(102).multinomial(n,np.full(n,1/n),size=20000)/n
def bygroup(a,m):
    return a.reshape(len(a)//m,-1).mean(1)
def ci(W,x):
    low,high=np.quantile(W@x,[.025,.975])
    return dict(mean=x.mean(),lo=low,hi=high)
def analyze(s,tabs,parameters):
    idx,meta,Z,M,T,masks=read(s)
    parameters[s]={}
    sc=mu(Z)
    g=np.array([q['group'] for q in idx])
    for kind,step in [('text',2),('calc',1)]:
        dev,test=[masks[p,kind] for p in ['dev','test']]
        nt=sum(test)//step;W=bootstrap(nt)
        t=sc[test]
        truth=np.array([q['truth'] for q in idx])[test]
        mode=Z[test].argmax(2)+1
        for j,k in enumerate(keys):
            tabs['coverage'].append(dict(model=s,kind=kind,key=k,median_mass=np.median(M[test,j]),
                    min_mass=min(M[test,j]),inside=T[test,j].mean(),mean=t[:,j].mean(),sd=t[:,j].std(),
                    mode_acc=(mode[:,j]==truth).mean() if step==1 else '',
                    prob_correct=softmax(Z[test,j],axis=-1)[np.arange(nt),truth-1].mean() if step==1 else ''))
        G=lambda a:bygroup(a,step)
        for k,a in [('E-C',t[:,1]-t[:,2]),('XE-XC',t[:,3]-t[:,4]),
                   ('specific',t[:,1]-t[:,2]-t[:,3]+t[:,4]),('order',t[:,keys.index('CE')]-t[:,keys.index('EC')]),
                   ('E-N',t[:,1]-t[:,0]),('C-N',t[:,2]-t[:,0])]:
            tabs['effects'].append(dict(model=s,kind=kind,contrast=k,**ci(W,G(a)),fraction_positive=np.mean(a>0)))
        def risk(label,y,D,J=slice(None)):
            e={k:G((p[test][:,J]-y[test][:,J])**2) for k,p in D.items()}
            for k,val in e.items():
                stat=ci(W,val)
                tabs['risk'].append(dict(model=s,kind=kind,task=label,rule=k,rmse=np.sqrt(stat['mean']),**stat))
            return e
        def decide(task,e,k,refs,dyn):
            ref=min(refs,key=lambda j:e[j].mean())
            diff=np.stack([e[j]-e[k] for j in refs],1)
            boot=(W@diff).min(1)
            lower=np.quantile(boot,.05/16)
            gain=1-e[k].mean()/max(e[ref].mean(),1e-20)
            tabs['decisions'].append(dict(model=s,kind=kind,task=task,rule=k,ref=ref,mse=e[k].mean(),refmse=e[ref].mean(),
                gain=gain,delta=diff.mean(0).min(),lower=lower,rms_action=dyn,
                verdict='secondary' if step==1 else 'abstain' if task=='both' and dyn<.1 else 'pass' if gain>=.1 and lower>0 else 'fail'))
        for j,k in [(1,'E'),(2,'C')]:
            y=sc[:,j]
            D,p=simple(Z[:,0],y,dev)
            parameters[s][kind+k]=p
            e=risk(k,y[:,None],{l:a[:,None] for l,a in D.items()})
            decide(k,e,'fixed',['base','constant','shift','odds','tilt'],np.mean((y[test]-t[:,0])**2)**.5)
        y,D,p=compose(Z,dev)
        parameters[s][kind+'both']=p
        e=risk('both',y,D)
        dyn=np.mean([np.mean((D[k][test]-D['baseline'][test])**2) for k in ['first','last']])**.5
        for name in ['compose','product']:
            decide('both',e,name,['baseline','first','last','average','add'],dyn)
        for name,I in [('agree',[0,3]),('conflict',[1,2])]:risk(name,y,D,I)
def controls():
    x=np.arange(1.,6.)
    assert np.allclose(affine(x,x),[1,0])
    assert np.allclose(affine(x,6-x),[0,2])
    assert np.allclose(affine(x,x*.2+2.4),[.2,1.6])
    sc=np.zeros((20,len(keys),5))
    rng=np.random.default_rng(5)
    sc[:]=rng.standard_normal(sc.shape)
    for a in 'EC':
        for b in 'EC':
            sc[:,keys.index(a+b)]=sc[:,keys.index(a+'0')]+sc[:,keys.index('0'+b)]-sc[:,keys.index('00')]
    y,D,p=compose(sc,np.arange(20)<10)
    assert np.allclose(y,D['product']) and np.mean((y-D['average'])**2)>.02
if __name__=='__main__':
    controls()
    if sys.argv[1:]:
        tabs={k:[] for k in ['risk','decisions','effects','coverage']};params={}
        for s in sys.argv[1:]:analyze(s,tabs,params)
        for k,v in tabs.items():write(k,v)
        (root/'fits.json').write_text(json.dumps(params,indent=2))
    print('ok')
