"""C217. All row exchanges. An affine parallelism violation or an angle violation suffices."""
from base217 import *
def decisions(X,M,P,p,q,r):
    lookup={};tasks=[[] for _ in X]
    for v,E in P.items():
        d=sum(map(abs,v))
        for i,j in E:
            lookup[min(i,j),max(i,j)]=d,E
            tasks[i].append((i,j,E));tasks[j].append((i,j,E))
    bound=int(4*r)
    def angular(i,j,a,b):
        return q*signed(ip(M,i,j,a,b))>=p*ip(M,i,j,i,j)*ip(M,a,b,a,b)
    def same(i,j,a,b):
        return all(abs(c-d-e+f)<=bound for c,d,e,f in zip(X[i],X[j],X[a],X[b]))
    def test(u,v):
        def z(i):return v if i==u else u if i==v else i
        d,E=lookup[u,v]
        angle=True;radius=True
        for i,j in E:
            if u==i or v==i:continue
            if not angular(i,j,*((v,u) if (u,v) in E else (u,v))):angle=False
            if not same(i,j,*((v,u) if (u,v) in E else (u,v))):radius=False
            if not (angle or radius):return d,False,False
        for a,b,T in tasks[u]+tasks[v]:
            x,y=z(a),z(b)
            for c,e in T:
                if c==a:continue
                k,l=z(c),z(e)
                if angle and not angular(x,y,k,l):angle=False
                if radius and not same(x,y,k,l):radius=False
                if not (angle or radius):return d,False,False
        return d,angle,radius
    H=defaultdict(Counter);W=[]
    for i,j in pairs(len(X)):
        d,a,b=test(i,j)
        H[d].update(n=1,angle=int(a),raw=int(b),both=int(a*b))
        if a and b:W.append((i,j))
    return H,W
def main():
    H=[];W=[];L=[]
    for t,k,X,Z,y,r,M,P,p,q in cases():
        if t==2:continue
        C,D0=decisions(X,M,P,p,q,r)
        assert sum(z['n'] for z in C.values())==2016
        for d,c in sorted(C.items()):H.append(dict(model=t,face=k,h=d,**c))
        for i,j in D0:L.append(dict(model=t,face=k,i=i,j=j))
    for (t,d),G in group(H,'model','h').items():
        W.append(dict(model=t,h=d,**{u:sum(z[u] for z in G) for u in ['n','angle','raw','both']}))
    emit('echanger',H);emit('echanges',W)
    if L:emit('ouverts',L)
    for z in W:print(*z.values(),flush=True)
if __name__=='__main__':main()
