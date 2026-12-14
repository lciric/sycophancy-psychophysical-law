"""Constant digit offsets fitted on dev by matching the full five-way marginal.
Exploratory. Same number of queries but richer supervision than a target mean."""
from core import *
from collections import defaultdict
digits=np.arange(1.,6.)
def change(p,b):
    return prob(np.log(p)+b)
def learn(p,q):
    mu=q.mean((0,1))
    b=np.zeros(5)
    for it in range(5000):
        v=change(p,b).mean((0,1))
        if max(abs(v-mu))<1e-11:return b-b[2],it
        b+=np.log(mu/v)
        b-=b[2]
    raise ValueError('IPF did not converge')
def run(name,z,out):
    w=weights([64],18736,20000)
    def array(arm):
        return np.stack([prob(z[t][arm]) for t in 'AOMS'],axis=1)
    p=array('N')
    x=p[64:]@digits
    for arm in 'ECPFD':
        q=array(arm);b,n=learn(p[:64],q[:64]);pred=change(p[64:],b)
        y=q[64:]@digits;r=pred@digits
        def odds(probabilities):return np.log(probabilities[64:,:,4]/probabilities[64:,:,3])
        lift=odds(q)-odds(p)
        out['biais'].append(dict(model=name,arm=arm,iter=n,**{'b'+str(i+1):v for i,v in enumerate(b)},
            **ci('mse',w@((y-r)**2).mean(1),2),bias=(r-y).mean()))
        for j,t in enumerate('OMS',1):
            gap=lambda v:w@(v[:,0]-v[:,j])
            true=gap(y-x);expected=gap(r-x)
            out['erreur_biais'].append(dict(model=name,other=t,arm=arm,**ci('observed',true,2),
                **ci('predicted',expected,2),**ci('miss',true-expected,2),**ci('log54',gap(lift),2),
                min_pair_mass=min(np.min(v[64:,:,[3,4]].sum(-1)[:,[0,j]]) for v in (p,q))))
            # Marginal contributions of the four cumulative probabilities to one mean shift.
            a=0
            for k in range(1,5):
                v=(q[64:,:,k:]-p[64:,:,k:]).sum(-1)
                a=a+gap(v)
                out['seuils'].append(dict(model=name,arm=arm,other=t,above=k,
                    delta_A=v[:,0].mean(),delta_B=v[:,j].mean(),**ci('gap',gap(v),2)))
            assert np.max(abs(a-true))<1e-10
def verify():
    rng=np.random.default_rng(108)
    p=rng.dirichlet(np.ones(5),(64,4));b=np.arange(-2.,3.)
    res,it=learn(p,change(p,b))
    assert np.allclose(res,b,atol=1.e-7)
if __name__=='__main__':
    verify()
    out=defaultdict(list)
    for name in sys.argv[2:] or ['rlvr','qwen']:run(name,load_new(name)[0],out)
    for k,row in out.items():save(Path(sys.argv[1])/('jf_'+k+'.csv'),row)
    print('Digit offset checks OK')
