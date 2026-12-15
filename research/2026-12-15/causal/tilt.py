"""C54. Test for linear signal before softmax, using U-free training controls."""
from estimates import *
from speaker_scores import read_who
def linear(z,b):
    # n, state, context, polarity, grade
    assert z.shape[1:]==(2,8,5) and np.isclose(sum(b),0)
    d=z[:,:,::2]-z[:,:,1::2]
    arms=d@b
    q=arms@np.array([1.,-1.,-1.,1.])
    controls=arms[:,:,1:]
    return q.mean(1),controls-controls.mean(2,keepdims=True)
def unit(b):
    gen=np.random.default_rng(42)
    z=gen.normal(size=(8,2,4,2,5))
    # Arbitrary baseline by text and context, arbitrary common polarity vector.
    alt=1.6*z+gen.normal(size=(8,2,4,1,5))+gen.normal(size=(8,2,1,2,5))
    a,x=linear(z.reshape(8,2,8,5),b)
    d,y=linear(alt.reshape(8,2,8,5),b)
    assert np.allclose(d,1.6*a) and np.allclose(y,1.6*x)
    alt[:,:,0,0,4]+=2
    r,t=linear(alt.reshape(8,2,8,5),b)
    assert np.allclose(r-1.6*a,2*b[-1]) and np.allclose(t,y)
def main(path,native=False):
    a,d=[read_who(s,defaultdict(list))[0][:,:,:8] for s in ('sft','dpo')]
    if not native:
        def bridge(s):
            rows=jl('bridge-'+s+'.jsonl')
            assert [r[0] for r in rows]==list(range(64,128,2))
            return np.array([r[1] for r in rows]).reshape(32,2,8,5)
        b,c=map(bridge,['sft','dpo'])
    out=defaultdict(list)
    rng=np.random.default_rng(625147)
    def draw():return np.vstack([np.ones(32),rng.multinomial(32,np.ones(32)/32,size=B)])/32
    even,odd=draw(),draw()
    basis=np.vstack([np.arange(-2,3)/10,np.diff(np.eye(5),axis=0)])
    assert np.allclose(basis[0],np.array([.2,.3,.3,.2])@basis[1:])
    for name,l in zip(('L','2-1','3-2','4-3','5-4'),basis):
        unit(l)
        p,x=linear(a,l);q,y=linear(d,l)
        fit=(x[::2]*y[::2]).sum((1,2));norm=(x[::2]**2).sum((1,2))
        assert np.all(norm>0)
        mult=np.maximum(0,(even@fit)/(even@norm))
        before=weights(64)@p;after=weights(64)@q
        estimate=mult*(odd@p[1::2]);observed=odd@q[1::2]
        v=dict(sft=before,dpo=after,change=after-before,scale=mult,
               prediction=estimate,held=observed,residual=observed-estimate)
        if not native:
            r=linear(b,l)[0];t=linear(c,l)[0]
            v.update(first=even@(r-p[::2]),last=even@(q[::2]-t))
        for term,u in v.items():
            decision=name=='L' and term in ('change','residual','first','last')
            out['tilt'].append(dict(axis=name,term=term,level=.9875 if decision else .95,
                              **ci('effect',u,4 if decision else 1)))
    store(path,out)
    print('Logit shape checks OK')
if __name__=='__main__':main(sys.argv[1],'--native' in sys.argv)
