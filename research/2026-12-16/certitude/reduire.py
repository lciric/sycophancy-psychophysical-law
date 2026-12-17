"""C216. Prune candidate placements by positive raw dot products with already forced pairs."""
from angles import *
from graphe import components
def placements(G):
    D=[set() for _ in G]
    for c in components(G):
        for i in c:
            for j in G[i]&set(c):D[j].add(i)
    return D
def compat(M,U,D):
    # For every parallel direction and one forced witness (a,b), each (i,j) needs a partner.
    count=0
    for E in U:
        fixed=[(a,b) for a,b in E if len(D[a])==len(D[b])==1]
        if not fixed:continue
        for i,j in E:
            if len(D[i])==len(D[j])==1:continue
            def fits(u,v):return u!=v and (u==i and v==j or all(ip(M,u,v,a,b)>0 for a,b in fixed))
            keep=[(u,v) for u in D[i] for v in D[j] if fits(u,v)]
            count+=len(D[i])+len(D[j])
            D[i]={u for u,v in keep};D[j]={v for u,v in keep}
            count-=len(D[i])+len(D[j])
    return count
def complete(D):
    G=[set() for _ in D]
    for j,S in enumerate(D):
        for i in S:G[i].add(j)
    return placements(G)
def find(M,U,D):
    # Find an actual rival by a single transposition in the remaining graph.
    def ok(i,j):
        def p(a):return j if a==i else i if a==j else a
        for E in U:
            for a,b in E:
                if i not in (a,b) and j not in (a,b):continue
                if any(ip(M,p(a),p(b),p(c),p(d))<=0 for c,d in E if a!=c):return False
        return True
    candidates=[(i,j) for i,j in pairs(64) if i in D[j] and j in D[i]]
    return [p for p in candidates if ok(*p)]
def compute(M,P,G,orders):
    U=[e for d,e in P.items() if sum(map(abs,d)) in orders]
    D=placements(G);cols=lambda:sum(map(len,D))-64
    start=cols();r=0
    while True:
        prev=cols()
        compat(M,U,D);D=complete(D)
        assert all(i in g for i,g in enumerate(D))
        if cols()==prev:break
        r+=1
    alt=find(M,U,D)
    return dict(start=start,remain=cols(),rounds=r,unique=int(cols()==0),false=len(alt),
                witness=string(alt[0]) if alt else '',unresolved=int(cols()!=0 and not alt))
def main():
    H=[];W=[]
    A=group(read('angles'),'model','face');C=group(read('droits'),'model','face')
    for (t,k),X,Z,y in tables():
        if t==2:continue
        G=[set(parse(r['allowed'])) for r in C[str(t),str(k)]]
        good={int(v['order']) for v in A[str(t),str(k)] if not int(v['bad'])}
        M=matrix(X);P=directions(Z)
        for tag,O in [('edges',{1}),('odd13',{1,3}),('all',{1,2,3,4,5})]:
            if O<=good:H.append(dict(model=t,face=k,test=tag,**compute(M,P,G,O)))
    for (t,j),B in group(H,'model','test').items():
        W.append(dict(model=t,test=j,n=len(B),**{u:sum(r[u] for r in B) for u in ['start','remain','unique','unresolved']},
                       other=sum(r['false']>0 for r in B),swaps=sum(r['false'] for r in B)))
        print(*W[-1].values())
    emit('eliminations',H);emit('reduction',W)
if __name__=='__main__':main()
