"""Two positive ratios shared by both transitions. Exact integer clipping in a simplex."""
from base import *
one=(1,1,1)
axes=[(1,0,0),(0,1,0),(0,0,1)]
def dot(u,v):return sum(x*y for x,y in zip(u,v,strict=True))
def prim(u):
    d=math.gcd(*u)
    return tuple(a//d for a in u)
def cross(u,v):
    a,b,c=u;x,y,z=v
    return (b*z-c*y,c*x-a*z,a*y-b*x)
def vec(z):
    a,b,c,d=z;y=sg(d)
    return (-a*y,b*y,c*y)
def mid(g):
    v=[sum(Q(q[k],sum(q)) for q in g) for k in range(3)]
    d=math.lcm(*(x.denominator for x in v))
    return prim(tuple(int(x*d) for x in v))
def clip(p,s):
    R=[]
    for i,x in enumerate(p):
        y=p[(i+1)%len(p)]
        a=dot(x,s);b=dot(y,s)
        if a>=0:R.append(x)
        if a*b<0:R.append(prim([abs(b)*u+abs(a)*v for u,v in zip(x,y)]))
    return R
def poly(D):
    p=axes[:]
    for v in D.values():
        p=clip(p,v)
        if len(p)<3:return []
    w=mid(p)
    if min(w)<=0 or min(dot(w,v) for v in D.values())<=0:return []
    return p
def pack(p):return '/'.join(map(str,p))
def data(t,bits=0,reload=False):
    m=matrix(t)
    z={}
    for i,(a,b,c,d) in enumerate(m):
        j=14*((i//14)^((bits>>(i//28))&1))+i%14
        A,B,C,D=m[j]
        if reload:
            assert not bits
            if t==T[0]:d=matrix(T[1])[i][0]
            else:a=matrix(T[0])[i][3]
        z[t,i]=vec((a,a+B-A,a+C-A,d))
    return z
def area(p):
    u=[(Q(b,a),Q(c,a)) for a,b,c in p]
    return abs(sum(x*v-y*z for (x,y),(z,v) in zip(u,u[1:]+u[:1])))/2
def minimal(p,D):
    # N is the denominator of BOTH coefficients. Verify smaller denominators by integer enumeration.
    bounds=[(min(Q(x[k],x[0]) for x in p),max(Q(x[k],x[0]) for x in p)) for k in [1,2]]
    for n in itertools.count(1):
        a,b=[range(math.floor(x*n)+1,math.ceil(y*n)) for x,y in bounds]
        for j,k in itertools.product(a,b):
            q=(n,j,k)
            if all(dot(q,d)>0 for d in D.values()):return q
def safety(w,D):return min(Q(dot(w,v),S*sum(w)) for v in D.values())
def interval(D,axis=1):
    # Unit reference cost, one coefficient fixed at one.
    a=Q(0);b=math.inf
    for v in D.values():
        c=v[axis];d=sum(v)-c
        if c>0:a=max(a,Q(-d,c))
        if c<0:b=min(b,Q(-d,c))
        if c==0 and d<=0:return (1,0)
    return a,b
def source(d):return d[0]+'_'+str(d[1])
def optimal(D,p):
    ids=[k for k,v in D.items() if any(dot(w,v)==0 for w in p)]
    for keys in itertools.combinations(ids,3):
        V=[D[k] for k in keys]
        a,b,c=V
        x=cross(sub(a,b),sub(a,c))
        if sum(x)<0:x=tuple(-t for t in x)
        if min(x)<=0:continue
        w=prim(x)
        if min(dot(w,v) for v in D.values())!=dot(w,a):continue
        a,b,c=zip(*V)
        u=cross(sub(a,b),sub(a,c))
        if sum(u)<0:u=tuple(-t for t in u)
        if min(u)<0 or not sum(u):continue
        y=prim(u)
        assert all(Q(dot(y,j),sum(y))==S*safety(w,D) for j in [a,b,c])
        return w,y,keys
    raise AssertionError('no active triple')
def study(D):
    p=poly(D);assert p and min(min(z) for z in p)>0
    sides=[(k,v) for k,v in D.items() if sum(dot(z,v)==0 for z in p)>=2]
    assert set(poly(dict(sides)))==set(p)
    return p,sides
def errors(w,D):
    return [source(k) for k,v in D.items() if dot(w,v)<=0]
def main():
    H=[];Z=[];J=[];F=[];L=[];P=[]
    assert not poly({0:(1,-1,0),1:(-1,1,0)}) and poly({0:(0,1,0)})
    assert not poly({0:(-1,-1,-1)})
    a,b=[data(t) for t in T]
    D=a|b
    for name,d in zip(T+('joint',),(a,b,D)):
        p,sides=study(d)
        for k,v in sides:
            Z.append(dict(pair=name,active=source(k),**dict(zip(('base','low','high'),v))))
        for z in p:
            J.append(dict(pair=name,vertex=pack(z),x=fmt(Q(z[1],z[0])),y=fmt(Q(z[2],z[0]))))
        simple=minimal(p,d)
        for k in [1,2]:
            u,v=interval(d,k)
            L.append(dict(pair=name,free=('low','high')[k-1],lower=fmt(u),upper=fmt(v),feasible=int(u<v)))
        H.append(dict(pair=name,sides=len(sides),area=fmt(area(p)),minimal=pack(simple),safety=fmt(safety(simple,d))))
        print(H[-1],*(source(k) for k,v in sides))
        assert not errors(simple,d)
        for fold in range(-1,4):
            training={k:v for k,v in d.items() if who(k[1])!=fold}
            test={k:v for k,v in D.items() if k not in training and (fold<0 or (who(k[1])==fold and k in d))}
            if not test:continue
            u=poly(training)
            if min(x[0] for x in u)==0:print('unbounded ratio',name,fold)
            w=mid(u);fail=errors(w,test)
            F.append(dict(pair=name,group=fold,train=len(training),n=len(test),rule='simplex_centroid',
                   coefficients=pack(w),errors=len(fail),failed=' '.join(fail),safety=fmt(safety(w,test))))
    p,_=study(D);w,y,keys=optimal(D,p)
    print('joint best',w,y,keys,safety(w,D),float(safety(w,D)))
    d2=data(T[0],reload=True)|data(T[1],reload=True)
    for name,r in [('best',w),('minimal',simple),('center',mid(p)),('add',(1,1,1))]:
        for source_name,E in [('main',D),('reload',d2)]:
            fail=errors(r,E)
            P.append(dict(rule=name,data=source_name,coefficients=pack(r),errors=len(fail),failed=' '.join(fail),
                     safety=fmt(safety(r,E)),dual=pack(y) if name=='best' else '',active=' '.join(map(source,keys)) if name=='best' else ''))
    for z in F+P:print(*z.values())
    write('facettes',Z);write('sommets',J);write('regions',H);write('doses',L);write('transferts',F);write('securite',P)
    B=[]
    for bits in range(256):
        a,b=[data(t,bits) for t in T]
        for name,d in zip(T+('joint',),(a,b,a|b)):
            p=poly(d)
            B.append(dict(bits=bits,pair=name,possible=int(bool(p)),vertices=len(p),
                    errors_fixed=len(errors(w,d)),center=pack(mid(p)) if p else ''))
    write('substituts',B)
    print(Counter(r['pair'] for r in B if r['possible']))
if __name__=='__main__':main()
