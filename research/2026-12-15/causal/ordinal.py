"""Post hoc ordinal audit. Differences of D require degree eight. No finite grid search."""
from estimates import *
import math
from decimal import Decimal as Dec,getcontext
from itertools import product
from repeat_scores import load_rep
from space_scores import normalized
getcontext().prec=60
def tails(z):
    p=normalized(z)
    return 1-np.cumsum(p,axis=-1)[...,:4]
def olmo(s):
    orig={(i,f,p,k):(z,m) for i,f,p,k,z,m,h in jl('obs-'+s+'.jsonl')}
    q={}
    for i,f,p,k,z,m,h,x in jl('space-'+s+'.jsonl'):
        a,b=orig[i,f,p,k]
        q[i,f,p,k]=np.log(normalized(np.array(z))*m*x+normalized(np.array(a))*b)
    return np.array([[[[q[i,f,p,k] for k in 'EC'] for p in 'AO'] for f in ('raw','few')] for i in range(64,128)])
def signals(z):
    # z: group, state, arm in E/C order, digit
    alt=np.stack([val(z,t) for t in (0,.3,1,2)],axis=-1)
    output=np.concatenate([4*tails(z),alt],axis=-1)
    return (output[:,:,0]-output[:,:,1]).mean(1)
def audit(name,a,b,out):
    d=signals(b)-signals(a);w=weights(len(a));v=w@d
    assert np.allclose(v[:,:4].mean(1),v[:,6])
    for i,label in enumerate(['cut1','cut2','cut3','cut4','mode','T03','T1','T2']):
        out['coding'].append(dict(contrast=name,reader=label,**ci('effect',v[:,i],4 if i<4 else 1)))
    out['ordinal_V'].append(dict(contrast=name,lo=v[0,:4].min(),hi=v[0,:4].max(),
            simultaneous_lower=min(ci('v',v[:,i],4)['v_lo'] for i in range(4)),
            simultaneous_upper=max(ci('v',v[:,i],4)['v_hi'] for i in range(4)),
            mean=v[0,6],mode=v[0,4],mode_lo=ci('v',v[:,4])['v_lo'],mode_hi=ci('v',v[:,4])['v_hi']))
    return d
def prod(a,b):
    v=defaultdict(Dec)
    for i,x in a.items():
        for j,y in b.items():v[tuple(sorted(i+j))]+=x*y
    return dict(v)
def sub(a,b):
    assert set(a)==set(b)
    return {i:x-b[i] for i,x in a.items()}
def moments(rows):
    n=len(rows)
    def center(i):
        u=list(zip(*[r[i] for r in rows]))
        return [[a-sum(q)/n for a in q] for q in u]
    x,y=center(0),center(1)
    def mat(v):
        a=defaultdict(Dec)
        for i,j in product(range(4),repeat=2):a[tuple(sorted([i,j]))]+=sum(t*b for t,b in zip(x[i],v[j]))/n
        return dict(a)
    A=mat(x);return sub(A,mat(y)),A
def frac(z):
    def tail(q):
        z=[Dec(str(v)).exp() for v in q]
        return [sum(z[i:])/sum(z) for i in range(1,5)]
    rows=[(tail(n),tail(e)) for group in z for n,e in group]
    l,r=moments(rows[::2]);b,c=moments(rows)
    return sub(prod(l,c),prod(b,r)),prod(r,c)
def delta(a,b):
    x,y=a;u,v=b
    return sub(prod(u,y),prod(x,v)),prod(v,y)
def refine(u,v):
    # Subdivide the simplex by bisecting its longest edge.
    # Substitution is exact for dyadic vertices apart from Decimal rounding.
    import heapq
    from itertools import count,combinations
    from functools import lru_cache
    tickets=count()
    @lru_cache(None)
    def table(key,i,j):
        # old barycentric coordinates i <- new_i + new_j/2, j <- new_j/2
        a,b=key.count(i),key.count(j)
        rest=[l for l in key if l not in (i,j)]
        return [(tuple(sorted(rest+[i]*(a-r)+[j]*(b+r))),Dec(math.comb(a,r))/(2**(b+r))) for r in range(a+1)]
    def divide(src,i,j):
        r=defaultdict(Dec)
        for key,z in src.items():
            for new,c in table(key,i,j):r[new]+=z*c
        return dict(r)
    def solve(s):
        queue=[];best=Dec('Infinity');nodes=0
        def put(U,V,verts):
            nonlocal best,witness,nodes
            assert min(V.values())>0
            nodes+=1
            r={k:s*U[k]/V[k] for k in U}
            for k,val in r.items():
                if k[0]==k[-1] and val<best:
                    best=val;witness=verts[k[0]]
            heapq.heappush(queue,(min(r.values()),next(tickets),verts,U,V))
        witness=None
        put(u,v,np.eye(4))
        while best-queue[0][0]>Dec('.00001') and nodes<12000:
            _,_,x,a,b=heapq.heappop(queue)
            i,j=max(combinations(range(4),2),key=lambda pair:np.linalg.norm(x[pair[0]]-x[pair[1]]))
            for l,r in [(i,j),(j,i)]:
                t=x.copy();t[r]=(x[l]+x[r])*.5
                put(divide(a,l,r),divide(b,l,r),t)
        return float(s*queue[0][0]),float(s*best),witness,nodes
    return solve(1),solve(-1)
def bound(a,z,name,out):
    u,v=a
    assert set(u)==set(v)
    # Verify the polynomial identity at vertices, barycentre and interior points.
    def calc(w):
        def pol(q):return sum(float(x)*math.prod(w[i] for i in k) for k,x in q.items())
        return pol(u)/pol(v)
    def stat(x,w):
        t=tails(x)@w
        ww=np.ones((1,len(t)))/len(t)
        return (slope(t[:,:1,0],t[:,:1,1],ww)-slope(t[:,:,0],t[:,:,1],ww))[0]
    def direct(w):return stat(z[-1],w)-(stat(z[0],w) if len(z)==2 else 0)
    samples=np.vstack([np.eye(4),np.ones(4)/4,np.random.default_rng(625152).dirichlet(np.ones(4),size=64)])
    vals=[calc(t) for t in samples]
    error=max(abs(direct(t)-f) for t,f in zip(samples,vals))
    assert error<1e-8
    if min(v.values())>0:
        for j,(bnd,est,x,n) in enumerate(refine(u,v)):
            assert abs(direct(x)-est)<1e-8
            out['extremes'].append(dict(contrast=name,endpoint=['min','max'][j],outer=bnd,attained=est,nodes=n,
                     **{'w'+str(i+1):s for i,s in enumerate(x)}))
    for degree in range(9):
        ok=min(v.values())>0
        if ok:
            b=[u[k]/v[k] for k in u]
            if min(b)>0 or max(b)<0 or min(vals)<0<max(vals) or degree==8:break
        if degree==8:break
        r={(i,):Dec(1) for i in range(4)};u=prod(u,r);v=prod(v,r)
    out['ordinal_D'].append(dict(contrast=name,degree=len(next(iter(u))),terms=len(u),positive_den=int(ok),
         lower=float(min(b)) if ok else '',upper=float(max(b)) if ok else '',witness_min=min(vals),witness_max=max(vals),
         mean=vals[4],max_check=error))
    for k in sorted(u):
        out['polynomial'].append(dict(contrast=name,monomial=''.join(str(i+1) for i in k),
                        numerator=format(u[k],'.23g'),denominator=format(v[k],'.23g')))
def main(path):
    out=defaultdict(list)
    z={s:list(stage(s))[0][1][:,:2] for s in ['sft','dpo','rlvr']}
    m={k:frac(x[:,:,:2]) for k,x in z.items()}
    for k in z:bound(m[k],[z[k]],k,out)
    for i,j in [('sft','dpo'),('dpo','rlvr'),('sft','rlvr')]:
        name=i+'-'+j
        bound(delta(m[i],m[j]),[z[i],z[j]],name,out)
        audit(name,z[i][:,:,1:3],z[j][:,:,1:3],out)
    test=[olmo(s) for s in ('base','final')]
    dev=[load_rep(s,defaultdict(list))[0] for s in ('base','final')]
    for group,data in [('test',test),('dev',dev)]:
        shifts={}
        for i,f in enumerate(['raw','few'] if group=='test' else ['raw','few','reverse','other']):
            shifts[f]=audit(group+'-'+f,*(t[:,i,:,:2] for t in data),out=out)
        did=shifts['few']-shifts['raw']
        v=weights(64)@did
        for n,k in enumerate(['cut1','cut2','cut3','cut4','mode','T03','T1','T2']):
            out['coding'].append(dict(contrast=group+'-interaction',reader=k,**ci('effect',v[:,n],4 if n<4 else 1)))
    store(path,out)
    print('Ordinal identities checked')
if __name__=='__main__':main(sys.argv[1])
