"""C212. Exact joint frontier for unannounced regime variation and target noise."""
from base212 import *
from certificat import graph,SCALE,UNIT
def tables(s):
    A=[list(map(int,r['values'].split())) for r in read('tables') if r['task']=='external' and int(r['s'])==s and r['panel']=='all']
    Y=[[list(map(int,row)) for row in np.asarray(z['A'])*UNIT] for z in banks()[:2]]
    assert len(A)==128 and all(np.array_equal(np.array(y)/UNIT,z['A']) for y,z in zip(Y,banks()))
    G,D=zip(*[graph(A,y) for y in Y])
    assert D[0]==D[1]
    return np.array(G),np.array(D[0])
def edges(c):return list(zip(c,c[1:]+c[:1]))
def total(G,c):return sum(int(G[i,j]) for i,j in edges(c))
def bellman(T):
    n=len(T);p=[0]*n;b=[-1]*n
    for _ in range(n):
        change=-1
        for i,row in enumerate(T):
            a=p[i]
            for j,u in enumerate(row):
                if a+u<p[j]:p[j]=a+u;b[j]=i;change=j
        if change<0:
            assert all(p[j]-p[i]<=u for i,row in enumerate(T) for j,u in enumerate(row))
            return p,None
    for _ in range(n):change=b[change]
    C=[change];k=b[change]
    while k!=change:
        assert k not in C and k>=0
        C.append(k);k=b[k]
    C.reverse()
    assert sum(T[i][j] for i,j in edges(C))<0
    return None,C
def ratio(A,B):
    # All directed cycles with zero denominator must have positive cost.
    assert np.min(B)>=0
    m=len(A);H=A+A.T;J=B+B.T
    i,j=np.where(np.tril(J,-1)>0)
    if not len(i):
        assert bellman((A.astype(object)*m-(1-np.eye(m,dtype=int))).tolist())[0] is not None
        return None
    h=int(np.argmin(H[i,j].astype(float)/J[i,j]))
    C=[int(i[h]),int(j[h])]
    A=A.astype(object);B=B.astype(object)
    while True:
        t=F(total(A,C),total(B,C))
        T=A*t.denominator-B*t.numerator
        p,v=bellman(T.tolist())
        if v is None:return t,C,p
        assert total(B,v)>0
        C=v
def singles(A,B):
    # Shortest path in an unchanged graph to return to the changed row.
    D=A.copy()
    for k in range(len(A)):D=np.minimum(D,D[:,k,None]+D[None,k,:])
    assert (D.diagonal()==0).all()
    M=B+D.T
    np.fill_diagonal(M,np.iinfo(np.int64).max)
    return M.min(1),M.argmin(1)
def line(G,D,s,c):
    a=total(G[s],c)
    b=sum(max(int(G[s,i,j])-int(G[1-s,i,j]),0) for i,j in edges(c))
    d=total(D,c)
    return F(a,d),F(b,d)
def witness(G,s,c):
    return ' '.join(map(str,[i for i,j in edges(c) if G[s,i,j]>G[1-s,i,j]]))
def hull(G,D):
    # Candidate cycle cuts at d=0 and at first tie when noise=0.
    H=[np.maximum(G[s]-G[1-s],0) for s in (0,1)]
    end=min(ratio(G[s],H[s])[0] for s in (0,1))
    assert 0<end<1
    cache={}
    def at(x):
        if x not in cache:
            z=[]
            for s in (0,1):
                M=G[s].astype(object)*x.denominator-H[s].astype(object)*x.numerator
                val,c,p=ratio(M,D)
                z.append((val/x.denominator,s,c,p))
            z.sort()
            y,s,c,p=z[0];assert y>=0
            a,b=line(G,D,s,c);assert a-b*x==y
            cert=[]
            for u in (0,1):
                M=G[u].astype(object)*x.denominator*y.denominator-H[u].astype(object)*x.numerator*y.denominator-D.astype(object)*x.denominator*y.numerator
                q,_=bellman(M.tolist());assert q is not None
                cert.append(q)
            cache[x]=(y,s,c,a,b,cert)
        return cache[x]
    def dig(l,r):
        y,s,c,a,b,_=at(l)
        z,t,e,f,g,_=at(r)
        if a-b*r==z or f-g*l==y:return
        x=(f-a)/(g-b);assert l<x<r
        at(x)
        dig(l,x);dig(x,r)
    dig(F(0),end)
    for x,(y,s,c,a,b,v) in sorted(cache.items()):
        yield x,y,s,c,v
def fake():
    A=np.array([[0,1,7],[7,0,1],[1,7,0]])
    D=np.ones_like(A)-np.eye(3,dtype=int)
    assert ratio(A,D)[0]==1
    # identical endpoints are harmless
    assert ratio(A,np.zeros_like(A)) is None
    # both full matchings correct, mixed rows can reverse a pair
    g=np.array([[[0,5],[-3,0]],[[0,-3],[5,0]]])
    a=list(hull(g,np.array([[0,1],[1,0]])))
    assert a[0][1]==1 and a[-1][0]==F(1,4)
def main():
    fake()
    K=[];W=[];Z=[];S=[]
    for src in (0,1):
        G,D=tables(src)
        assert np.max(np.abs(G))*(2*len(D)+2)<2**63-1
        for s in (0,1):
            v,j=singles(G[s],G[1-s])
            print(src,s,'single errors',sum(v<0),'ties',sum(v==0),flush=True)
            for i in I:
                S.append(dict(source=src,baseline=s,row=i,next=j[i],gain=int(v[i]),sign=sign(int(v[i]))))
        for x,y,s,c,v in hull(G,D):
            K.append(dict(source=src,spread=x,radius=y/UNIT,bound_x=round(float(x),10),bound_y=round(float(y/UNIT),12),
                          side=s,cycle=' '.join(map(str,c)),changed=witness(G,s,c)))
            for u in (0,1):W.append(dict(source=src,spread=x,side=u,dual=' '.join(map(str,v[u]))))
            print(src,round(float(x),7),round(float(y/UNIT),8),s,c,witness(G,s,c),flush=True)
        for s in (0,1):
            x,c,p=ratio(G[s],np.maximum(G[s]-G[1-s],0))
            Z.append(dict(source=src,baseline=s,spread=x,bound=round(float(x),9),cycle=' '.join(map(str,c)),changed=witness(G,s,c),dual=' '.join(map(str,p))))
    emit('frontiere',K);emit('potentiels',W);emit('extremes',Z);emit('isolations',S)
if __name__=='__main__':main()
