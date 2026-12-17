"""C214. Relative slack in control scores, arbitrary ordered recalibration, then a common concave right-hand link."""
from ancres import *
from collections import deque
def weights(G,j,a,b):
    H=defaultdict(list)
    for g,x,y,V in G:
        assert x==(H[g][-1][0] if H[g] else 0)
        H[g].append((y,min(a*v[2*j]+b*v[2*j+1] for v in V)))
    return list(H.values())
def evaluate(H,p,q):
    # For threshold s, k anchors strictly below s. Choose the smallest coefficient in the feasible index interval.
    out=Counter()
    for W in H:
        A=[(x*(q-p),1,i+1) for i,(x,v) in enumerate(W)]+[(x*(q+p),0,i) for i,(x,v) in enumerate(W)]
        c=[y for x,y in W]+[0];Q=deque([0])
        out[0]+=c[0]
        for x,t,k in sorted(A,key=lambda z:(z[0],-z[1])):
            old=c[Q[0]]
            if t:
                while Q and c[Q[-1]]>=c[k]:Q.pop()
                Q.append(k)
            elif Q[0]==k:Q.popleft()
            out[x]+=c[Q[0]]-old
        assert list(Q)==[len(W)]
    m=0;s=0;last=0;v=None
    for x,h in sorted(out.items()):
        m+=(x-last)*s
        if x and (v is None or m<v[0]):v=m,x
        s+=h;last=x
    assert s==0
    return v
def checkfake():
    # Finite direct enumeration of monotone integer assignments.
    for C in itertools.product([-2,1],repeat=3):
        W=list(zip([3,5,8],C))
        a,x=evaluate([W],1,2)
        b=min(sum(v*(min(t,j)-min(t,i)) for v,i,j in zip(C,[0,u,w],[u,w,z]))
          for u in range(3,10) for w in range(max(u,5),16) for z in range(max(w,8),25) for t in (3,5,8,9,15,24))
        assert a==b
def main():
    checkfake()
    G=groups('NR')
    R=[];W=[]
    for j in range(6):
        for name,a,b in [('D',0,1),('A',1,0),('two_fifths',5,-2)]:
            H=weights(G,j,a,b)
            L=reduce214(G,j)
            lower=min(a*v[0]+b*v[1] for _,v in events(optimum(L,a,b)))
            assert evaluate(H,0,1)[0]==lower
            def safe(v):return v>=0 if name=='two_fifths' else v>0
            assert safe(lower)
            n=1<<22;lo=0;hi=n-1
            if safe(evaluate(H,hi,n)[0]):lo=hi
            else:
                while hi>lo+1:
                    k=(hi+lo)//2
                    if safe(evaluate(H,k,n)[0]):lo=k
                    else:hi=k
            u,t=evaluate(H,lo,n);v,x=evaluate(H,hi,n)
            assert safe(u) and (lo==hi or not safe(v))
            R.append(dict(j=j,goal=name,lo=F(lo,n),hi=F(hi,n),safe=rnd(lo/n),fail=rnd(hi/n),value=F(v,n*U*48),kink=F(x,n*U)))
            for p in (1,5,10,20,50,100):
                v,x=evaluate(H,p,1000)
                W.append(dict(j=j,goal=name,rate=F(p,1000),ok=int(safe(v)),value=F(v,1000*U*48),kink=F(x,1000*U)))
        print(j,[z['safe'] for z in R[-3:]],flush=True)
    emit('relache',R);emit('tolerances',W)
if __name__=='__main__':main()
