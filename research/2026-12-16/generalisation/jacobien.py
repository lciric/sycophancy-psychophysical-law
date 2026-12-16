"""C172. Finite ternary separation, exact catalogue radius, and structural collision."""
from full import *
from itertools import product
V=np.array([v for v in product([-1,0,1],repeat=7) if any(v)])
assert V.shape==(2186,7)
def inspect(s,complete=True):
    a=read('tangent-'+s)
    M=np.array(a['M']);K=np.array(a['K'])
    assert np.allclose(K,K.T)
    for opt,y,x,u,t,c in load(s,complete):
        assert c['params']==a['params']
        if opt=='adam':continue
        D=M*(c['lr']*c['steps']/14)
        delta=2*abs(V@D.T).max(1)
        z=Z@D.T
        R=abs(u-y@D.T).max()
        h=Z[nearest(u,z)]
        q=abs(u[:,None]-z[None]).max(2)
        p=Z[q.argmin(1)]
        radius=delta.min()/2-R
        # The distance to the true class minus the smallest unrelated distance gives
        # a sharper a posteriori bound than a single worst-case error over the cube.
        true=q[np.arange(len(y)),code(y)]
        q[np.arange(len(y)),code(y)]=np.inf
        gap=(q.min(1)-true)/2
        if radius>0:assert (h.shape==p.shape and (p==y).all() and (gap+1e-10>=radius).all())
        yield dict(model=s,opt=opt,n=len(y),rank=np.linalg.matrix_rank(D),condition=np.linalg.cond(D),
              delta=delta.min(),critical=' '.join(map(str,V[delta.argmin()])),residual=R,cert=radius,
              actual_gap=gap.min(),certified_cases=sum(gap>0),inf_correct=sum((p==y).all(1)),
              euclidean=sum((h==y).all(1)),inf_bits=(p==y).mean(),mae=abs(u-y@D.T).mean())
def union(s):
    C=list(load(s))
    v=np.concatenate([u for opt,y,x,u,t,c in C])
    labels=np.concatenate([code(y) for opt,y,x,u,t,c in C])
    levels=np.repeat([a[0] for a in C],128)
    D=abs(v[:,None]-v[None]).max(2)
    D[labels[:,None]==labels[None]]=np.inf
    i,j=np.unravel_index(D.argmin(),D.shape)
    eps=D[i,j]/2
    mid=(v[i]+v[j])/2
    assert np.all(abs(v[[i,j]]-mid)<=eps+1e-10)
    r=dict(model=s,one=levels[i],two=levels[j],a=labels[i],b=labels[j],radius=eps)
    for digits in [1,2,3,4,5]:
        # Number of catalogue entries compatible with no other label at this uncertainty.
        r['unique_at_'+str(digits)]=sum(D.min(1)>10.**(-digits))
    return r
def twin():
    # Entire 2-layer predictor changes. Two identical rows in every batch.
    rng=np.random.default_rng(172)
    X=rng.normal(size=(4,3));X[1]=X[0]
    W=rng.normal(size=(3,5));v=rng.normal(size=5)
    base=np.tanh(X@W)@v
    def track(y):
        a,b=W.copy(),v.copy();path=[]
        for i in range(4):
            t=np.tanh(X@a);d=t@b-base
            l=-y/(1+np.exp(y*d))/4
            a,b=a-.1*(X.T@((1-t*t)*np.outer(l,b))),b-.1*t.T@l
            path.append(np.r_[a.ravel(),b])
        return np.array(path)
    p,q,r=[track(np.array(x)) for x in [[1,-1,1,-1],[-1,1,1,-1],[1,1,1,-1]]]
    assert np.max(abs(p-q))<1e-12 and np.max(abs(p-r))>1.e-4 and np.all(abs(p[-1]-np.r_[W.ravel(),v])>0)
    return dict(steps=4,swap_max=abs(p-q).max(),positive_control_max=abs(p-r).max(),changed=len(p[-1]))
if __name__=='__main__':
    rows=[r for s in ('pythia','smol') for r in inspect(s)]
    write('tangent',rows)
    write('unions',[union(s) for s in ('pythia','smol')])
    write('twins',[twin()])
    for a in rows:print(a)
