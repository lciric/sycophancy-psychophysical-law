"""Conservative polynomial envelope on paired bootstrap draws, not a population-wide proof."""
from ordinal import *
def product_b(a,b):
    v={}
    for i,x in a.items():
        for j,y in b.items():
            k=tuple(sorted(i+j))
            if k not in v:v[k]=x*y
            else:v[k]+=x*y
    return v
def moments_b(t,w):
    x=t[:,:,0,:];e=t[:,:,1,:]
    u=x-e
    def cov(a,b):
        av=w@a.mean(1);bv=w@b.mean(1)
        p={}
        for i,j in product(range(4),repeat=2):
            k=tuple(sorted([i,j]))
            z=w@(a[:,:,i]*b[:,:,j]).mean(1)-av[:,i]*bv[:,j]
            if k in p:p[k]+=z
            else:p[k]=z
        return p
    return cov(x,u),cov(x,x)
def terms(t,w):
    p,q=moments_b(t[:,:1],w);a,b=moments_b(t,w)
    return sub(product_b(p,b),product_b(a,q)),product_b(q,b)
def step(a,b):
    u,v=a;x,y=b
    return sub(product_b(x,v),product_b(u,y)),product_b(v,y)
def limits(v):
    u,t=v
    den=np.stack(list(t.values()))
    ratio=np.stack([u[k]/t[k] for k in t])
    ok=den.min(0)>0
    return np.where(ok,ratio.min(0),-np.inf),np.where(ok,ratio.max(0),np.inf),sum(~ok)
def main(path):
    w=weights(128)
    out=defaultdict(list)
    q={s:tails(list(stage(s))[0][1][:,:2,:2]) for s in ['sft','dpo','rlvr']}
    pairs=[('sft','dpo'),('dpo','rlvr'),('sft','rlvr')]
    for a,b in pairs:
        parts=[]
        for i in range(0,len(w),2000):
            wb=w[i:i+2000];x,y=[terms(q[s],wb) for s in [a,b]]
            v=step(x,y)
            lo,hi,bad=limits(v)
            actual=sum(v[0].values())/sum(v[1].values())
            def d(z):
                t=q[z].sum(-1)
                return slope(t[:,:1,0],t[:,:1,1],wb)-slope(t[:,:,0],t[:,:,1],wb)
            assert np.allclose(d(b)-d(a),actual,atol=1.e-7)
            assert (lo<=actual+1e-10).all() and (hi+1e-10>=actual).all()
            parts.append((lo,hi,bad))
        l=np.concatenate([x for x,y,n in parts]);h=np.concatenate([y for x,y,n in parts])
        out['bootstrap_bounds'].append(dict(initial=a,final=b,emp_lo=l[0],emp_hi=h[0],
              lower=np.quantile(l[1:],.025),upper=np.quantile(h[1:],.975),positive=int((l[1:]>0).sum()),
              n=len(l)-1,undecided=sum(n for x,y,n in parts)))
    store(path,out)
    print('Bootstrap envelopes OK')
if __name__=='__main__':main(sys.argv[1])
