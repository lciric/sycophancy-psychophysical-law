"""C216. Primal/dual integer verification and the complete fixed-calibration compatibility graph."""
from base216 import *
def verify(X,Z,G):
    R=[];H=[]
    assert len(G)==16
    for j,r in enumerate(G):
        assert j==int(r['column'])
        d=int(r['den']);t=int(r['radius']);coef=parse(r['coefficients'])
        J=parse(r['indices']);w=parse(r['weights'])
        assert d>0 and t>0 and len(coef)==7 and len(set(J))==len(J)==len(w)
        assert all(0<=i<64 for i in J) and sum(map(abs,w))>0
        A=[tuple(z)+(1,) for z in Z]
        v=[dot(a,coef) for a in A]
        assert max(abs(d*x[j]-z) for x,z in zip(X,v))==t
        assert all(dot(w,[A[i][s] for i in J])==0 for s in range(7))
        assert dot(w,[X[i][j] for i in J])*d==t*sum(map(abs,w))
        H.append((d,v));R.append(F(t,d))
    q=max(R)
    V=[(d,v,q.numerator*d//q.denominator) for d,v in H]
    G=[{j for j in range(64) if all(abs(a*d-v[j])<=t for a,(d,v,t) in zip(x,V))} for x in X]
    assert all(i in g for i,g in enumerate(G))
    return q,G
def graphs():
    P=group(read('optimum'),'model','face')
    for (t,k),X,Z,y in tables():
        q,G=verify(X,Z,P[str(t),str(k)])
        yield t,k,Z,y,q,G
def components(G):
    reach=[g.copy() for g in G]
    for i,g in enumerate(reach):
        for u in reach:
            if i in u:u.update(g)
    return sorted(set(tuple(sorted(j for j in r if i in reach[j])) for i,r in enumerate(reach)))
def main():
    H=[];W=[]
    for t,k,Z,y,q,G in graphs():
        C=components(G);V=[(i,j) for i,j in pairs(64) if j in G[i] and i in G[j]]
        H.append(dict(model=t,face=k,radius=q/scale,delta=rnd(q/scale),extra=sum(map(len,G))-64,swaps=len(V),
                rigid=sum(len(c)==1 for c in C),largest=max(map(len,C)),parts=string([len(c) for c in C if len(c)>1])))
        for i,g in enumerate(G):W.append(dict(model=t,face=k,i=i,allowed=string(sorted(g))))
        if t<2:print(*H[-1].values(),flush=True)
    emit('graphe',H);emit('droits',W)
if __name__=='__main__':main()
