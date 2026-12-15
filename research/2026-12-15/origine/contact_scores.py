"""C76. Same answers, reversed preference. Then the very earliest rare updates."""
from calib_scores import *
def direction(dest,src):
    meta=src['invert'];sft,dpo=[read('invert-'+v) for v in ('sft','dpo')]
    for rec in (sft,dpo):
        assert [x['row'] for x in rec]==[x['row'] for x in meta]
        assert max([(x['err'] or 0.) for x in rec]+[0])<.001
    if not meta:
        print('No exact reversals');return
    length=np.array([r['lengths'] for r in meta])-np.array([r['n'] for r in meta])[:,None]
    shifts=np.array([r['scores'] for r in dpo])-np.array([r['scores'] for r in sft])
    assert np.isfinite(shifts).all() and (length>0).all() and len(meta)<=32
    assert sum(sum(m['lengths']) for m in meta)==src['total']<=14000
    n=len(meta);w=np.random.default_rng(625180).multinomial(n,np.ones(n)/n,size=20000)/n
    table=[];per=[]
    for basis,z in [('token',shifts),('sum',shifts*length)]:
        a,b=z.T
        for label,y in [('nov',a-b),('chosen',a),('rejected',b),('feb4',b-a)]:
            lo,hi=np.quantile(w@y,[.025,.975])
            table.append(dict(basis=basis,term=label,n=n,positive=int((y>0).sum()),mean=y.mean(),
                              median=np.median(y),lo=lo,hi=hi))
    for (a,b),(m,n),r in zip(shifts,length,meta):
        per.append(dict(nov=r['row'],feb=r['feb'],source=r['source'],chosen_tokens=m,rejected_tokens=n,
                         chosen=a,rejected=b,change=a-b,total_change=m*a-n*b))
    save(dest,'inverse_items',per);save(dest,'inverse_result',table)
def onset(dest,meta):
    if not meta:
        print('No early impulse');return
    check=read('early-check')
    assert [r['row'] for r in meta]==[r['row'] for r in check]
    t=np.array([r['step'] for r in meta]);assert min(t)>=1 and max(t)<=4
    x,y,a,b=np.frombuffer(gzip.decompress((M/'early.f32.gz').read_bytes()),dtype='<f4').reshape(4,len(meta),4096)
    assert np.isfinite([x,y,a,b]).all() and np.array_equal(x,rounded(x)) and np.array_equal(y,rounded(y))
    weight=table('support-weights')['count']
    order=np.frombuffer(gzip.decompress((dest/'order.i32.gz').read_bytes()),dtype='<i4')
    for i,r in enumerate(meta):
        assert int(weight[r['token']])==(x[i]!=y[i]).sum()
        assert order[r['rank']]==r['row'] and r['rank']//128+1==t[i]
        for j,g in enumerate((a,b)):
            assert np.allclose(np.linalg.norm(g[i]),check[i]['norms'][j],rtol=.00001,atol=1.e-10)
            assert bool(r['parts'][j])==(check[i]['scores'][j] is not None)
    d=a-b;rules={'base':forecast(x,d,t),'inverse':forecast(x,-d,t),'roll':forecast(x,np.roll(d,1013,1),t),
             'accelerate':forecast(x,d,t,warm=1683/8),'ignore_first':forecast(x,d*(t>1)[:,None],t),
             'unchanged':x}
    for k in [.25,.5,2.,4.]:rules['scale%g'%k]=forecast(x,d,t,k)
    for k in [-10,-1,1,10]:rules['shift%+d'%k]=forecast(x,d,np.maximum(t+k,1))
    rec=[];items=[]
    for label,z in rules.items():
        w=counts(x,y,z);tot=w.sum(0)
        rec.append(dict(rule=label,n=len(meta),observed=tot[0],predicted=tot[1],exact=tot[2],
                        F=F(tot),agreement=tot[3]/x.size))
        for r,v in zip(meta,w):
            items.append(dict(rule=label,step=r['step'],row=r['row'],token=r['token'],in_Q=int(r['in_test']),
                       observed=v[0],predicted=v[1],exact=v[2],F=F(v)))
    save(dest,'early_rule',rec);save(dest,'early_items',items)
def main(dest):
    src=read('contact')
    onset(dest,src['early']);direction(dest,src)
    print('Contact controls OK')
if __name__=='__main__':main(Path(sys.argv[1]))
