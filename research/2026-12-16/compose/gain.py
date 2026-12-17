"""C213. Gain before saturation, all positive gains, no grid. Fractions at every crossing."""
from commun213 import *
def knots(H):
    return [(t,y) for t,y,b in curve(H)]
def intervals(A,B):
    # At every t require A(t)>q B(t/q), A and B have unit input gain.
    # An interval with a zero endpoint is open at zero. Upper None means +infinity.
    if A[0][1]*B[0][0]<=B[0][1]*A[0][0]:return []
    blocked=[]
    for reverse in [False,True]:
        K,H=(B,A) if not reverse else (A,B)
        for t,y in K:
            # At the fixed knot t of K, the other curve is evaluated at z*t.
            # z=q for K=B. z=1/q for K=A.
            starts=[];x0=z0=0
            for x,v in H:
                z=(v*t-x*y)*(-1 if reverse else 1)
                if z<=0:
                    if z0>0:starts.append((F(x*z0-x0*z,t*(z0-z)),F(x,t)))
                    else:starts.append((F(x0,t),F(x,t)))
                elif z0<=0 and x0:
                    starts.append((F(x0,t),F(x0*z-x*z0,t*(z-z0))))
                x0,z0=x,z
            # Beyond the last knot, H is flat; sign determined by v - z*y
            slope=y*(1 if reverse else -1)
            if slope<0:
                u=F(x0,t) if z0<=0 else F(v,y)
                starts.append((u,None))
            elif z0<=0:
                starts.append((F(x0,t),None if not slope else F(v,y)))
            for l,r in starts:
                if reverse:l,r=F(0) if r is None else 1/r,None if not l else 1/l
                assert l>=0 and (r is None or l<=r)
                blocked.append((l,r))
    return free(blocked)
def free(blocked):
    low=F(0);out=[]
    for a,b in sorted(blocked,key=lambda r:r[0]):
        if low<a:out.append((low,a))
        if b is None:return out
        low=max(low,b)
    return out+[(low,None)]
def combine(A,B):
    out=[]
    for a,b in A:
        for c,d in B:
            i=max(a,c);j=d if b is None else b if d is None else min(b,d)
            if j is None or i<j:out.append((i,j))
    return out
def support(H,q):
    # Integer test at q=a/b. Scale both sets of margins by b.
    z=[(c,x*(q.numerator if k=='sft' else q.denominator)) for _,k,c,x in H]
    K=list(curve(z))
    v,t=min((v,t) for t,v,s in K)
    return F(v,q.denominator*U),F(t,q.denominator*U)
def quotient(G,j):
    A=clean(G,j,'both');B=clean(G,j,'harm')
    times=sorted(set(abs(x) for c,x in A+B if x))
    S=[]
    for t in times:
        a=sum(c*ramp(x,t) for c,x in A);b=sum(c*ramp(x,t) for c,x in B)
        assert a>0 and b>0
        S.append((F(b,a),F(t,U)))
    lo,t=min(S);hi,u=max(S)
    return dict(low=lo,high=hi,lower=rnd(lo),upper=rnd(hi),t_min=t,t_max=u)
def make_row(key,i,j):
    return dict(**key,lo=i,hi=j if j is not None else 'inf',lower=rnd(i),upper=rnd(j) if j is not None else 'inf')
def main():
    assert intervals([(4,8)],[(2,2)])==[(0,4)]
    assert intervals([(1,-1)],[(1,-2)])==[(F(1,2),None)]
    assert not intervals([(1,1)],[(3,3)])
    H=[];W=[];Z=[];J=[]
    for part in ('both','harm'):
        allsets=[[(F(0),None)] for _ in range(2)]
        for l,G in decks().items():
            for j in (0,1,2):
                k=dict(lang=l,role=j,part=part)
                if part=='both':Z.append(dict(**k,**quotient(G,j)))
                A,B=(knots(clean(G,j,part,m)) for m in ['math','sft'])
                V=intervals(A,B)
                E=list(signed(G,j,part))
                assert any(a<1 and (b is None or b>1) for a,b in V)
                for q in (F(i,37) for i in range(1,186,3)):
                    assert (support(E,q)[0]>0)==any(lo<q and (hi is None or q<hi) for lo,hi in V)
                for lo,hi in V:
                    H.append(make_row(k,lo,hi))
                    for bound in (lo,hi):
                        if bound:
                            v,t=support(E,bound);assert v==0
                            W.append(dict(**k,q=bound,cut=t))
                for i in (0,1):
                    if j or i:allsets[i]=combine(allsets[i],V)
        for i,S in enumerate(allsets):
            for a,b in S:J.append(make_row(dict(part=part,include_self=i),a,b))
    emit('gains',H);emit('limites',W);emit('fractions',Z);emit('ensemble',J)
    for z in J:print(z)
if __name__=='__main__':main()
