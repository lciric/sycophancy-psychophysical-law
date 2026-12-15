"""Apply a fixed sampler and transport the C69 calendar to new input rows."""
from order_search import *
def schedule(s,h,p):
    groups=[]
    for j in range(7):
        a=np.flatnonzero(s==j)
        a=np.random.default_rng(42).permutation(a)
        groups.extend(a[h[a]])
    perm=np.array(groups)[p]
    assert np.array_equal(np.sort(perm),np.where(h)[0])
    ranks=np.full(len(h),-1)
    ranks[perm]=np.arange(len(perm))
    return perm,ranks
def timeline(path):
    s,h,raw,p=layout()
    perm,ranks=schedule(s,h,p)
    n=len(p);E,lr=envelope((n+127)//128)
    src=read('rare-index');indices={v:int(k) for k,v in src['previous'].items()}
    assert len(indices)==len(src['previous'])
    positions=[]
    for r in read('comparison')['previous']:
        row=indices.get(r['key'],-1)
        assert bool(r['signed']['nov'])==(row>=0)
        t=ranks[row] if row>=0 else -1
        positions.append(dict(lot=r['lot'],index=r['index'],source=r['source'],nov=row,position0=t,
                              step=1+t//128 if t>=0 else '',lr=lr[t//128] if t>=0 else ''))
    save(path,'prior_positions',positions)
    with gzip.GzipFile(filename='',mode='wb',fileobj=(path/'order.i32.gz').open('wb'),mtime=0) as f:
        f.write(perm.astype('<i4').tobytes())
    dbl=src['double']
    tokens=np.array(list(map(int,dbl)))
    pairs=np.array(list(dbl.values()))
    assert np.all(h[pairs]) and (pairs[:,0]<pairs[:,1]).all()
    z=table('support-weights')['small'][tokens]
    a=table('support-archive')
    assert (a['nov0_n'][tokens]==2).all()
    # With-BOS comparison is computed with an independently reconstructed keep mask if available.
    def bounds(rank):
        t=rank[pairs]//128
        lo,hi=E[t].T
        return lo+hi*(t[:,0]!=t[:,1]),np.maximum(lo,hi),int(np.sum(t[:,0]==t[:,1]))
    def report(name,rank,restrict=None):
        v,b,same=bounds(rank)
        ok=np.ones(len(v),bool) if restrict is None else restrict
        return dict(order=name,n=int(ok.sum()),same_lot=int(np.sum((rank[pairs[:,0]]//128==rank[pairs[:,1]]//128)&ok)),
            rho=corr(z[ok],v[ok]),rho_max=corr(z[ok],b[ok]),violations=int(np.sum((z[ok]-v[ok])>1e-7)))
    checks=[report('fixed',ranks)]
    for shift in (-128,-1,1,128,128*100):
        checks.append(report('shift'+str(shift),(ranks+shift)%n))
    path_b=M/'nov1_plain.npy.gz'
    bos=np.load(__import__('io').BytesIO(gzip.decompress(path_b.read_bytes()))) if path_b.exists() else np.load(M/'nov1_plain.npy')
    hb=np.zeros(len(h),bool);hb[bos]=True
    assert (h>=hb).all() and len(bos)==269298
    _,rb=schedule(s,hb,np.searchsorted(np.sort(bos),bos))
    checks.append(report('with_bos',rb,hb[pairs].all(1)&(a['nov1_n'][tokens]==2)))
    base=checks[0]['rho']
    rng=np.random.default_rng(625147);w=np.zeros(len(h),int);dist=[]
    for b in range(1000):
        w[perm]=rng.permutation(n)
        e,_,_=bounds(w)
        dist.append(corr(z,e))
    save(path,'double_checks',checks)
    save(path,'double_null',[dict(draws=len(dist),low=min(dist),high=max(dist),mean=np.mean(dist),at_least=int(sum(v>=base for v in dist)))])
    print('Double control',checks[0],max(dist),'order hash',hashlib.sha256(perm.astype('<i4').tobytes()).hexdigest())
if __name__=='__main__':timeline(Path(sys.argv[1]))
