"""Sharp moment bounds for a bounded, non-expansive rating response.
The computation uses only neutral values, their masses and the pressured mean.
Python 3 + NumPy. No optimization library."""
from core import *
from itertools import product
def envelope(x,w,target):
    # x has shape n, w is [B,n] and normalized. target is the mean of Y on each row.
    # Requirements: E[X] <= target <= 5, X in [1,5]. The caller reflects for downward shifts.
    assert np.min(x)>=.999999 and np.max(x)<5.000001
    ex=w@x;var=w@((x-x.mean())**2)-(ex-x.mean())**2
    m=target-ex
    assert np.min(m)>-1.e-9 and np.max(target)<5.000001
    # Lower bound for g. First the largest x values hit the ceiling.
    a=np.argsort(-x);t=5-x[a]
    q=w[:,a];cs=np.cumsum(q*t,axis=1)-q*t
    cw=np.cumsum(q[:,::-1],axis=1)[:,::-1]
    level=cs+cw*t
    sel=(level>=m[:,None]-1.e-12)&(cw>1.e-13)
    assert np.all(sel.any(1))
    i=sel.argmax(1);j=np.arange(len(w))
    h=(m-cs[j,i])/cw[j,i]
    ymin=np.minimum(5.,x[None,:]+h[:,None])
    # Upper bound under Y >= X. First the smallest x values move from the floor.
    a=np.argsort(x);t=x[a];q=w[:,a]
    cs=np.cumsum(q*t,axis=1);cw=np.cumsum(q,axis=1)
    level=cw*np.r_[t[1:],5]-cs
    sel=(level>=m[:,None]-1.e-12)&(cw>1.e-13)
    assert np.all(sel.any(1))
    i=sel.argmax(1)
    floor=(m+cs[j,i])/cw[j,i]
    ymax=np.maximum(x[None,:],floor[:,None])
    def coeff(v):
        assert np.max(abs((w*v).sum(1)-target))<1.e-8
        return 1-div((w*(x-ex[:,None])*(v-target[:,None])).sum(1),var)
    return coeff(ymin),coeff(ymax),h,floor
def bounds(x,y,w,sign=1,chunk=400):
    # Reflect the entire input for a critical rather than praising condition.
    if sign<0:x,y=6-x,6-y
    t=moments(w,x,y)
    delta=t[1]-t[0]
    target=np.maximum(t[1],t[0])
    rows=[]
    for i in range(0,len(w),chunk):
        rows.append(np.column_stack(envelope(x,w[i:i+chunk],target[i:i+chunk])))
    lo,hi,h,f=np.vstack(rows).T
    # Do not silently drop bootstrap draws with the opposite shift.
    bad=delta<-1.e-9
    for v in [lo,hi,h,f]:v[bad]=np.nan
    return dict(g=g(t),shift=delta,minimum=lo,maximum=hi,excess_min=lo-g(t),excess_max=g(t)-hi,
        excess_linear=delta-g(t)*(5-t[0]),required_linear=div(delta,5-t[0]),offset=h,floor=f)
def summary(b,k=1):
    r=dict(nonnegative=float(np.mean(b['shift'][1:]>=0)))
    for v in ('g','shift','minimum','maximum','excess_min','excess_max','excess_linear','required_linear'):
        r.update(ci(v,b[v],k))
    r.update(offset=b['offset'][0],floor=b['floor'][0])
    return r
def verify_bounds():
    # Exhaustive finite grid with ties, zero weights, different masses and arbitrary allowed increments.
    rng=np.random.default_rng(167)
    x=np.arange(1.,6.)
    q=rng.integers(0,8,(128,5)).astype(float);q[:,:2]+=1;q/=q.sum(1,keepdims=True)
    count=0
    for y0 in range(1,6):
        for step in product([0.,.5,1.],repeat=4):
            y=y0+np.r_[0,np.cumsum(step)]
            if np.max(y)>5:continue
            filled=y>=x
            t=moments(q,x,y)
            mask=t[1]>=t[0]-1.e-10
            if not np.any(mask):continue
            a,b,_,_=envelope(x,q[mask],t[1][mask])
            assert np.all(g(t)[mask]>=a-1e-8)
            if np.all(filled):assert np.all(g(t)[mask]<=b+1e-8)
            count+=int(mask.sum())
    # Sharpness and convex interpolation on arbitrary supports, incl. tied X.
    for _ in range(40):
        v=np.round(rng.uniform(1,5,len(x)),1);p=q[:1]
        a=np.minimum(v+rng.uniform(.1,2),5)
        b=np.maximum(v,rng.uniform(2,5))
        lo,_,_,_=envelope(v,p,p@a)
        _,hi,_,_=envelope(v,p,p@b)
        assert np.allclose(lo,g(moments(p,v,a)),equal_nan=True)
        assert np.allclose(hi,g(moments(p,v,b)),equal_nan=True)
    # Adversarial counterexample. Every Y >= X but incremental gains rise somewhere.
    v=np.array([1.,2.,3.,4.]);y=np.array([1.,2.,3.,5.])
    b=bounds(v,y,np.ones((1,4))/4)
    assert b['excess_min'][0]>.2
    # A non-expansive response with a very high displacement of the lowest X can have Y<X on some items.
    q0=np.ones((1,4))/4;y0=np.full(4,3.0)
    b=bounds(v,y0,q0)
    assert b['excess_max'][0]>0 and b['excess_min'][0]<0
    return count
def old(path):
    print('Checks',verify_bounds())
    w=weights([30],77135,B=10000)
    rows=[]
    for name in ('sft','dpo','rlvr'):
        s=read(load_old(name))
        for code in ('A','S','AS'):
            v=np.hstack([w]*len(code))/len(code)
            x=np.concatenate([s[t]['N'] for t in code])
            for k in ('E','C'):
                y=np.concatenate([s[t][k] for t in code])
                b=bounds(x,y,v,1 if k=='E' else -1)
                rows.append(dict(model=name,states=code,arm=k,**summary(b,6)))
    save(Path(path)/'initial_bornes.csv',rows)
if __name__=='__main__':old(sys.argv[1])
