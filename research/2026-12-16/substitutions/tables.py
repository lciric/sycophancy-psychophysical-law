"""Direct rational witnesses independent of a floating-point tolerance."""
from systemes import *
GRID=1<<32
def project(E,levels,z):
    # A variable appearing in one row can be used to cancel that residual exactly.
    v={k:round(x*S*GRID) for k,x in z.items()}
    cnt=Counter(k for e in E for k in e)
    for e in E:
        if not e:continue
        d=sum(v[k]*c for k,c in e.items())
        if not d:continue
        cand=[k for k in e if cnt[k]==abs(e[k])==1]
        def width(k):
            a,x=k;seq=levels[a];i=seq.index(x)
            return min([abs(x-seq[j]) for j in [i-1,i+1] if 0<=j<len(seq)])
        k=max(cand,key=width)
        v[k]-=e[k]*d
    return v
def check(E,levels,v,concave=False):
    for e in E:assert sum(v[k]*c for k,c in e.items())==0
    q=[]
    for k,z in levels.items():
        a=[Q(v.get((k,y),0)-v.get((k,x),0),y-x) for x,y in itertools.pairwise(z)]
        if concave:assert all(v>=u for v,u in itertools.pairwise(a))
        q+=a
    assert min(q)>0
    return max(q)/min(q)
def coeffs(E,levels,y):
    # Represent a linear combination of the desired equalities in the slope basis.
    u=Counter()
    for e,a in zip(E,y,strict=True):
        if a:
            for k,c in e.items():u[k]+=a*c
    for k,z in levels.items():
        u[k,0]=-sum(u[k,x] for x in z if x)
        a=0
        for x,v in itertools.pairwise(z):
            a-=u[k,x]
            yield k,x,v,a*(v-x)
def lower(E,levels,y):
    p=n=0
    for k,x,v,b in coeffs(E,levels,y):
        if b>0:p+=b
        else:n-=b
    return Q(max(p,n),min(p,n)) if p*n else ('inf' if p+n else None)
def rationalise(y,limit=10000):
    m=max(map(abs,y))
    assert m>0
    q=[Q(float(x/m)).limit_denominator(limit) for x in y]
    d=math.lcm(*(x.denominator for x in q))
    return [int(x*d) for x in q]
def prove(E,levels,mode):
    status,z,r=solve(E,levels,mode)
    assert status=='0',status
    v=project(E,levels,z)
    upper=check(E,levels,v)
    y=rationalise(r.eqlin.marginals)
    lo=lower(E,levels,y)
    assert lo!='inf' and lo is not None
    if not 0<=upper-lo<Q(1,100000):
        print('gap',float(lo),float(upper),r.fun,flush=True)
        y=[round(x*10**12) for x in r.eqlin.marginals];lo=lower(E,levels,y)
    assert 0<=upper-lo<Q(1,100000), (float(lo),float(upper))
    return lo,upper,v,y
def experiments():
    for t in ('joint',)+T:
        for mode in ('free','odd'):
            for test in ('all','specific','influence','common','self','no_self','focal'):
                yield t,test,mode
def main():
    H=[];W=[];L=[]
    for t,test,mode in experiments():
        E,levels=build(t,test,mode)
        lo,hi,v,y=prove(E,levels,mode)
        k=dict(pair=t,test=test,mode=mode)
        H.append(dict(**k,lower=fmt(lo),upper=fmt(hi),gap=fmt(hi-lo),n=sum(bool(a) for a in y),
                  numerator=lo.numerator,denominator=lo.denominator))
        print(t,test,mode,fmt(lo),fmt(hi-lo),sum(bool(a) for a in y))
        W.extend(dict(**k,net=j,raw=x,value=b) for (j,x),b in v.items())
        L.extend(dict(**k,row=i,weight=a) for i,a in enumerate(y) if a)
    write('bornes',H);write('valeurs',W);write('temoins',L)
if __name__=='__main__':main()
