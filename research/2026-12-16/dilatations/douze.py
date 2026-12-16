"""Search over one transposition per bank with a shared derivative. Prune with rational dual rows."""
from ensemble import *
def solve(V):
    m=np.array(V,dtype=np.int64)
    g=m.sum(1)
    assert min(g)>0
    A=m/g[:,None]
    r=linprog(np.r_[np.zeros(len(A.T)),-1],np.c_[A,np.ones(len(A))],np.zeros(len(A)),
        bounds=[(0,1)]*len(A.T)+[(None,None)],method='highs-ds')
    assert r.success
    q=10**11
    z=[round(a*q) for a in r.x[:-1]]
    T=[int(a)*q for a in g]
    E=[-sum(v*int(x) for v,x in zip(z,row)) for row in V]
    ub=math.inf if min(E)<=0 else 1+max(Q(a,b) for a,b in zip(T,E))
    # Rational nonnegative combination of unnormalized rows.
    w=[round(a*10**13) for a in -r.ineqlin.marginals]
    l=[Q(a,int(b)) for a,b in zip(w,g)]
    D=math.lcm(*(x.denominator for x in l))
    y=[int(x*D) for x in l];d=math.gcd(*y)
    y=[a//d for a in y]
    lb=bound(V,y)
    assert lb<=ub and min(y)>=0
    return q,z,lb,ub,y
def bound(V,y):
    a=sum(sum(v)*i for v,i in zip(V,y))
    b=sum(max(0,-sum(i*x for i,x in zip(y,col))) for col in zip(*V))
    return math.inf if not b else 1+Q(a,b)
def table(X,cycles,mode):
    L=sorted({0}|{abs(v) if mode=='odd' else v for k,c in cycles.items() for v,s,j,i in cycle_terms(*X[k],c)})
    V=[slopes(*X[k],c,L,mode) for k,c in cycles.items()]
    return L,V
def search(X,mode,cap=300):
    data=defaultdict(list)
    for r in read('cibles'):
        if r['mode']==mode and r['bank'] in X and Q(r['k'])<=cap:data[r['bank']].append((Q(r['k']),parse(r['pair'])))
    assert set(data)==set(X)
    floor=Q(1,10**5)
    best=Q(cap)
    answer=None;H=[];calls=0
    def visit(C):
        nonlocal best,answer,calls
        if calls>=600:raise ArithmeticError('limit')
        calls+=1
        L,V=table(X,C,mode)
        q,z,lb,ub,y=solve(V)
        def record():
            support=[(k,c,a) for (k,c),a in zip(C.items(),y) if a]
            H.append(dict(mode=mode,bound=str(lb),banks=pack([k for k,c,a in support]),
                          swaps=pack([u for k,c,a in support for u in c]),multipliers=pack([a for k,c,a in support])))
        if lb>=best-floor:record();return
        if len(C)==len(X):
            if ub<best:
                best=ub;answer=(C,L,z,q)
                print('improved',mode,calls,fmt(ub),flush=True)
            record();return
        remaining=[k for k in data if k not in C]
        def size(k):return sum(r<best for r,c in data[k])
        k=min(remaining,key=lambda k:(size(k),-data[k][0][0]))
        for r,c in data[k]:
            if r>=best:break
            visit({**C,k:c})
    k=min(data,key=lambda k:(len(data[k]),-data[k][0][0]))
    for r,c in data[k]:
        if r>=best:break
        visit({k:c})
    return best,answer,H,calls
def apply(A,L,z,q,r):
    import bisect
    p,b=r.numerator,r.denominator
    knots=[0]
    for a,u,h in zip(L,L[1:],z):knots.append(knots[-1]+(u-a)*h)
    origin=knots[L.index(0)]
    def f(x):
        j=bisect.bisect_right(L,x)-1
        y=0 if j<0 else knots[j]+((x-L[j])*z[j] if j<len(z) else 0)
        return b*q*x+(p-b)*(y-origin)
    return [[f(x) for x in row] for row in A]
def transformed(A,L,z,q,r,mode):
    if mode=='common':return apply(A,L,z,q,r)
    Z=apply([[abs(x) for x in u] for u in A],L,z,q,r)
    return [[-v if x<0 else v for v,x in zip(y,u)] for y,u in zip(Z,A)]
def test(X,ans,r,mode):
    C,L,z,q=ans;Z={}
    for k,(A,Y) in X.items():
        V=transformed(A,L,z,q,r,mode)
        E=score(V,Y)
        u,i,j=min((E[i][j]+E[j][i],i,j) for i,j in itertools.combinations(range(len(A)),2))
        Z[k]=(u,i,j)
    return Z
def main():
    dataset={k:(*dyadic(X),Y) for k,X,Y in samples()}
    G=[];H=[];J=[]
    for mode in ('common','odd'):
        d,X,_=grid(dataset,mode)
        B={k:t for k,t in X.items() if 'adam' in k}
        k,a,P,n=search(B,mode)
        print(mode,fmt(k),n,len(P),'bounds',min((float(Q(r['bound'])) if r['bound']!='inf' else math.inf for r in P),default=math.inf))
        H+=P
        if a is None:continue
        C,L,z,q=a
        r=Q(math.floor(k*10**6)+1,10**6)
        Z=test(X,a,r,mode)
        print('missed',[k for k,(v,i,j) in Z.items() if v>=0])
        for key,(v,i,j) in Z.items():
            J.append(dict(mode=mode,bank=key,unit=d,selected=pack(C.get(key,[])),best=pack([i,j]),gap=v,threshold=str(k),
                     ratio=str(r),den=q))
        for i,v in enumerate(z):G.append(dict(mode=mode,lo=L[i],hi=L[i+1],step=v))
    if G:write('solution',G);write('candidats',J)
    write('coupures_duales',H)
if __name__=='__main__':main()
