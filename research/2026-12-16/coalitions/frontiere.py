"""C205. Predict validity by object-held-out threshold rules and report all counterexamples."""
from apparies import *
def threshold(x,y):
    # Positive iff x >= k. Largest minimizer breaks ties against calling A/B.
    z,idx,count=np.unique(x,return_inverse=True,return_counts=True)
    t=np.bincount(idx.reshape(-1),weights=np.where(y.ravel(),1,-1))
    risk=np.r_[0,np.cumsum(t)]+int((~y).sum())
    k=int(np.where(risk==risk.min())[0][-1])
    v=z[k] if k<len(z) else np.inf
    assert sum(((x>=v)!=y).ravel())==risk[k]
    return v
def main():
    H=[];W=[];L=[];P=[]
    for c in cubes():
        x=c.p;m=c.m
        y=(c.u!=0)
        rules={'majority':x*0,'mass':x,'abs':abs(m),'best':x/(1+np.exp(-abs(m))),'ratio':rate(x,m)}
        for name,z in rules.items():
            for j in range(8):
                hold=np.arange(16)//2==j
                k=threshold(z[:,~hold],y[:,~hold])
                test=z[:,hold]>=k
                true=y[:,hold]
                H.append(dict(model=c.key,variable=name,object=c.objects[j*2],cut=fmt(k),n=true.size,real=int(sum(true.ravel())),
                    FP=int((test&~true).sum()),FN=int((~test&true).sum())))
            full=threshold(z,y)
            t=[a for a in H if a['model']==c.key and a['variable']==name]
            W.append(dict(model=c.key,variable=name,in_sample=int(sum(((z>=full)!=y).ravel())),cut=fmt(full),n=y.size,
                FP=sum(a['FP'] for a in t),FN=sum(a['FN'] for a in t),errors=sum(a['FP']+a['FN'] for a in t)))
        r=rules['ratio']
        lo=rate(np.maximum(0,x-1e-4),np.maximum(0,abs(m)-1e-4))
        hi=rate(np.minimum(x+1e-4,1-1e-12),abs(m)+1e-4)
        for q in range(16):
            u,v=np.where(~y[:,q])[0],np.where(y[:,q])[0]
            if not len(u) or not len(v):continue
            i=u[lo[u,q].argmax()];j=v[hi[v,q].argmin()]
            L.append(dict(model=c.key,q=q,absent=i,present=j,min_absent=fmt(lo[i,q]),max_present=fmt(hi[j,q]),
                          separation=fmt(lo[i,q]/hi[j,q]),impossible=int(lo[i,q]>hi[j,q])))
            for scope,b in [('exact',c.strata),('letter',((2*c.X-1)*[signs(t) for t in c.train]<0).sum(1)),('all',c.strata*0)]:
                valid=b[u,None]==b[None,v]
                robust=(lo[u,q][:,None]>hi[v,q][None,:])&valid
                P.append(dict(model=c.key,q=q,scope=scope,eligible=int(valid.sum()),
                    inverted=int(((r[u,q][:,None]>r[v,q][None,:])&valid).sum()),robust=int(robust.sum())))
    write('frontiere',W);write('plis',H);write('separation',L);write('renversements',P)
    for t in W:print(t['model'],t['variable'],t['errors'])
if __name__=='__main__':main()
