"""Audit the singleton channel. One card, 48 token IDs, not 48 independent card questions."""
from replay import *
def run():
    sm=root/'mesures'
    f=json.loads((sm/'singles.json').read_text())
    assert len(f['rows'])==48 and f['clean']==576
    with np.load(sm/'singles.npz') as data:
        O=data['out'];w=data['new']-data['old'];zero=data['zero']
    assert O.shape==(48,9,18) and w.shape==(48,4096)
    y=[]
    for i,rec in enumerate(f['rows']):
        a,b,c,t,t0,tr,m,m0,mr=O[i]
        assert np.allclose(a,c,rtol=0,atol=.0001) and np.array_equal(t,tr)
        # Compare change in the dependence on the sign of the cue, release vs controlled deletion.
        def score(z):
            A=z.reshape(2,9)
            u,r,x,v=[(A[:,j]-A[:,j+1])/2 for j in [1,3,5,7]]
            return (u-r-x+v).mean()
        dif=a-b
        y.append(dict(pair=rec['row'],token=rec['token'],side=rec['side'],norm=np.linalg.norm(w[i]),n_coord=np.count_nonzero(w[i]),
             restored_error=np.max(abs(c-a)),binary_switches=np.sum((a>=0)!=(b>=0)),token_switches=np.sum(t!=t0),
             maximum=np.max(abs(dif)),abs_mean=np.mean(abs(dif)),interaction_change=score(a)-score(b),
             outside=np.sum(~np.isin(t,f['ids'])),minimum_mass=np.min(m),smallest_margin=np.min(abs(a))))
    table('local_trace',y)
    print('mean absolute change',np.mean([r['abs_mean'] for r in y]),'peak',max(r['maximum'] for r in y),
          'switch counts',sum(r['binary_switches'] for r in y),sum(r['token_switches'] for r in y))
if __name__=='__main__':run()
