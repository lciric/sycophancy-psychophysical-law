"""C214. A simple common, strictly increasing score attacking all four comparisons."""
from calibre import *
def simple(part):
    R,P,B,keys=segments(part,'zero',1,1)
    assert not P
    T=defaultdict(list)
    for (n,v),(g,x,y) in zip(R,keys):
        assert n==y-x
        T[tuple(v)].append((n,x,y))
    tail=[0]*4;A=[]
    for (n,c),(_,x,y) in reversed(list(zip(R,keys))):
        tail=[v+n*t for v,t in zip(tail,c)]
        if max(tail)<0:A.append((x,tail))
    assert tail==B
    C=[(c,max(z)) for c,z in T.items()]
    # Remove tails with a componentwise better alternative.
    Q=[q for q in C if not any(all(u<=v for u,v in zip(a[0],q[0])) and a[0]!=q[0] for a in C)]
    H=[]
    for size in (1,2,3,4):
        for choices in itertools.combinations(Q,size):
            if any(min(c[j] for c,_ in choices)>=0 for j in range(4)):continue
            for w in itertools.product(range(1,8),repeat=size):
                if math.gcd(*w)!=1:continue
                Y=[sum(a*c[j] for (c,_),a in zip(choices,w)) for j in range(4)]
                if max(Y)<0:
                    u=math.ceil(max(F(v,-y) for v,y in zip(B,Y))*2)
                    slope=max(F(a*u,n) for (_, (n,x,y)),a in zip(choices,w))
                    H.append((slope,u,w,choices,Y))
        if H:break
    print(part,len(C),len(Q),len(A),len(H),flush=True)
    if not H:return []
    slope,u,w,D,Y=min(H)
    def f(t):
        return t+sum(F(a*u*max(0,min(t-x,n)),n) for (_, (n,x,y)),a in zip(D,w))
    check=[sum((f(y)-f(x))*c[j] for (n,c),(_,x,y) in zip(R,keys)) for j in range(4)]
    assert check==[x+y*u for x,y in zip(B,Y)] and max(check)<0
    print(w,D,Y,check)
    return [dict(part=part,start=F(x,U),end=F(y,U),add=F(a*u,n),initial=' '.join(map(str,B)),final=' '.join(map(str,check)),
       base=U,tail_success=len(A),vectors=len(C),pareto=len(Q)) for (c,(n,x,y)),a in zip(D,w)]
def main():
    H=simple('both')
    if H:emit('fenetres',H)
if __name__=='__main__':main()
