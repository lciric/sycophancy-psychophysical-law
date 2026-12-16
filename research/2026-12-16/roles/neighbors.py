"""C147. Stress test with 100 positive reweightings that preserve the common component."""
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
    rng=np.random.default_rng(146)
    res=[]
    for j in range(100):
        p=rng.permutation(len(C))
        # Keep every question and the same total weight. Ratio 3:1 between the halves.
        d=.75*C[p[::2]].mean(0)+.25*C[p[1::2]].mean(0)
        for k,low,total in reduced(d):
            res.append(dict(replicate=j,arm=k,lowest=low,certified=total))
    a=np.array([r['lowest'] for r in res]).reshape(100,2)
    print('both',int((a.min(1)>=.75).sum()),'ranges',a.min(0),a.max(0))
    table('neighbors',res)
if __name__=='__main__':run()
