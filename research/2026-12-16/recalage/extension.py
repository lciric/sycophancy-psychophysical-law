"""C217. Verify elimination witnesses, then search the full set of possible labellings."""
from etoile import *
def verify_star(G,ok):
    forbidden=set()
    for rec in G:
        a,b,c=[int(rec[k]) for k in ('a','b','witness')]
        assert 0<=b<a<64 and 0<=c<64 and c not in (a,b)
        assert (b,a) not in forbidden
        for d in range(64):
            if d in (a,b,c) or (min(c,d),max(c,d)) in forbidden:continue
            assert not (ok(a,b,c,d) or ok(a,b,d,c)),(a,b,c,d)
        forbidden.add((b,a))
    root=int(G[0]['root']);N=list(parse(G[0]['neighbors']))
    assert len(N)==6
    assert sorted(N)==[u for u in range(64) if u!=root and (min(root,u),max(root,u)) not in forbidden]
    return root,N
def main():
    H=[];G=group(read('retraits'),'face')
    for t,k,X,Z,y,r,M,P,p,q in cases():
        if t!=0:break
        if (str(k),) not in G:continue
        ok=compatible(X,M,r,p,q)
        root,N=verify_star(G[str(k),],ok)
        print(k,root,'proof',flush=True)
        A,n,cut=finish(root,N,ok)
        print(k,n,len(A),cut,flush=True)
        if not cut:assert A
        exact=int(len(A)==1 and not cut)
        if exact:
            u=A[0]
            assert all((i^j).bit_count()==sum(a!=b for a,b in zip(Z[u[i]],Z[u[j]])) for i,j in pairs(64))
        H.append(dict(model=t,face=k,root=root,neighbors=string(N),nodes=n,solutions=len(A),stop=int(cut),unique=exact))
    assert len(H)==10
    emit('extension',H)
if __name__=='__main__':main()
