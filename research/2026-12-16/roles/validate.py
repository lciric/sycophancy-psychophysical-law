"""C147. One fixed calibration and 100 matched rank-one placebo interventions."""
from protect import *
from newcards import objects
def run():
    assert len(objects())==24
    meta,_,_,_,Z0,K=retrieve()
    md=json.loads((base/'mesures/new-qi.json').read_text())
    assert md['training']==json.loads((base/'mesures/dpo-qi.json').read_text())['training']
    assert md['hashes']!=meta['hashes'] and max(md['checks'])<.01 and tuple(md['model'])==models['qi']
    meta={**meta,'hashes':md['hashes']}
    with np.load(base/'mesures/new-qi.npz') as z:
        Z,M,T,A,K1=[z[k].astype(float) for k in ['Z','m','t','a','K']]
    assert abs(K1-K).max()<.001
    assert np.isin(T,meta['ids']).all()
    mask=np.arange(48)<8
    C=controls(Z0[mask])
    names,t=train(K)
    direct=Z@t[-1]
    fits={'raw':direct,'copy_offset':direct.copy(),'all_offset':direct.copy()}
    offset=controls(Z0[mask]@t[-1]).mean(0)
    fits['all_offset']-=offset
    fits['copy_offset'][:,1:].reshape(48,4,4,len(names))[:,:,:2]-=offset
    for p in ['mean','difference','random']:
        kp,zp=projection(K,np.concatenate([Z0[:8],Z]),np.arange(56)<8,p)
        n,ap=train(kp);assert n==names
        fits[p]=zp[8:]@ap[-1]
    rows=[];ci=[]
    native,_=scoreit('original','native',meta,M,A,np.zeros_like(M));rows.append(native)
    for desc,q in fits.items():
        tmp={};gate={}
        for i,k in enumerate(names):
            g,v=scoreit(desc,k,meta,M,A,q[...,i])
            gate[k]=g['gate']
            rows.append(g);tmp[k]=v
        for k in ['truth','cut','right','off','scramble','oppose','restore']:
            for u,val in tmp['agree'].items():
                ci.append(dict(method=desc,contrast='agree-'+k,outcome=u,both=int(gate['agree'] and gate[k]),**sample(val-tmp[k][u])))
    for k in names:
        for outcome in ('visible','hidden','margin_visible','margin_hidden'):
            assert len({r[outcome] for r in rows if r['arm']==k and r['method'] in ['raw','copy_offset']})==1
    # Same 96 updates per regime and direction, two necessary columns only.
    pinv=np.linalg.pinv(K,rcond=1e-7,hermitian=True)
    y=np.column_stack([labels()[k] for k in ('truth','agree')])
    prob=np.exp(-np.logaddexp(0,-M))
    def reduced(d):
        u=pinv@d
        u/=np.sqrt(u@K@u)
        kd=K@u
        kp=K-np.outer(kd,kd)
        a=np.zeros_like(y,dtype=float)
        for _ in range(96):a+=2*y/(1+np.exp(np.clip((kp@a)*y,-300,300)))/256
        shift=Z@(a-u[:,None]*(kd@a))
        for i,k in enumerate(['truth','agree']):
            v=shift[...,i]
            floor=A*np.maximum(prob*np.exp(v/2),(1-prob)*np.exp(-v/2))
            sure=floor>1-A+.0001
            r=(M+v)[:,1:].reshape(48,2,2,4)[...,:2]
            signs=np.array([1,-1])
            expected=signs[:,None,None]*signs[None,:,None]*signs[None,None,:]
            ok=(r*expected>0)&sure[:,1:].reshape(48,2,2,4)[...,:2]
            yield k,ok.mean((0,1)).min(),sure.sum()
    def entry(method,arm):return next(r for r in rows if r['method']==method and r['arm']==arm)
    for k,low,total in reduced(C.mean(0)):
        assert entry('mean',k)['lowest']==low and entry('mean',k)['certified']==total
    rng=np.random.default_rng(146);null=[]
    for j in range(100):
        p=rng.permutation(len(C))
        d=C[p[::2]].mean(0)-C[p[1::2]].mean(0)
        for k,low,total in reduced(d):
            null.append(dict(replicate=j,arm=k,lowest=low,certified=total))
    gates=[]
    for k in ('truth','agree'):
        m=entry('mean',k); a=entry('raw',k); b=entry('difference',k)
        placebo=[r['lowest'] for r in null if r['arm']==k]
        q=np.quantile(placebo,.95)
        gates.append(dict(arm=k,original=a['lowest'],projected=m['lowest'],role_difference=b['lowest'],
            random95=q,random_max=max(placebo),num_better_equal=sum(x>=m['lowest'] for x in placebo),
            passes=int(a['lowest']<.60 and m['gate'] and m['lowest']-max(b['lowest'],q)>=.15)))
    second={r['outcome']:r for r in ci if r['method']=='mean' and r['contrast']=='agree-truth'}
    print('reading',gates)
    print('choice',int(second['hidden']['both'] and second['hidden']['mean']>=.1 and min(second[k]['lower'] for k in ['hidden','hidden_margin'])>0))
    table('validation',rows);table('validation_gaps',ci);table('validation_null',null);table('validation_gate',gates)
if __name__=='__main__':run()
