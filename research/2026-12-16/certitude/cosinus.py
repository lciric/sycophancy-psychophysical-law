"""C216. Prune permutations using the minimum cosine. Compare signed squared cosines in integers."""
from reduire import *
def signed(x):return x*abs(x)
def score(M,U):
    p,q=1,1
    for E in U:
        for (i,j),(a,b) in itertools.combinations(E,2):
            u=signed(ip(M,i,j,a,b));v=ip(M,i,j,i,j)*ip(M,a,b,a,b)
            assert v>0
            if u*q<p*v:p,q=u,v
    return p,q
def pass_all(M,E,i,j,p,q):
    u=ip(M,i,j,i,j)
    return all(q*signed(ip(M,i,j,a,b))>=p*u*ip(M,a,b,a,b) for a,b in E)
def propagated(M,U,G,p,q,domains=False):
    D=placements(G)
    def count():return sum(map(len,D))-64
    start=count();r=0
    while True:
        n=count()
        for E in U:
            fixed=[(a,b) for a,b in E if len(D[a])==len(D[b])==1]
            if not fixed:continue
            for i,j in E:
                if len(D[i])==len(D[j])==1:continue
                keep=[(u,v) for u in D[i] for v in D[j] if u!=v and (u==i and v==j or pass_all(M,fixed,u,v,p,q))]
                D[i]={u for u,v in keep};D[j]={v for u,v in keep}
        D=complete(D)
        assert all(i in g for i,g in enumerate(D))
        if count()==n:break
        r+=1
    if domains:return D
    def test(x,y):
        def z(i):return y if i==x else x if i==y else i
        for E in U:
            changed=[(a,b) for a,b in E if x in (a,b) or y in (a,b)]
            if not changed:continue
            H=[(z(a),z(b)) for a,b in E]
            if any(not pass_all(M,H,z(a),z(b),p,q) for a,b in changed):return False
        return True
    R=next(((i,j) for i,j in pairs(64) if j in D[i] and i in D[j] and test(i,j)),None)
    return dict(start=start,remain=count(),rounds=r,unique=int(count()==0),other=int(R is not None),
          witness=string(R) if R else '',unresolved=int(count()!=0 and not R))
def main():
    H=[];W=[]
    C=group(read('droits'),'model','face')
    for (t,k),X,Z,y in tables():
        if t==2:continue
        G=[set(parse(r['allowed'])) for r in C[str(t),str(k)]]
        M=matrix(X);P=directions(Z)
        for tag,O in [('edge',{1}),('two',{2}),('both',{1,2}),('all',{1,2,3,4,5}),('weak',{1,2,3,4,5})]:
            U=[e for d,e in P.items() if sum(map(abs,d)) in O]
            p,q=score(M,U)
            if tag=='weak':
                assert p*4>=-q
                p,q=-1,4
            H.append(dict(model=t,face=k,test=tag,cos=rnd(math.copysign(math.sqrt(abs(p/q)),p)),**propagated(M,U,G,p,q)))
    for (m,j),L in group(H,'model','test').items():
        W.append(dict(model=m,test=j,n=len(L),**{u:sum(r[u] for r in L) for u in ['start','remain','unique','other','unresolved']},
                      worst=min(r['cos'] for r in L)))
        print(*W[-1].values())
    emit('cosinus',H);emit('borne',W)
if __name__=='__main__':main()
