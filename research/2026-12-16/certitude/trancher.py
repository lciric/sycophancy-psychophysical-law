"""C216. Complete finite search when forced-pair propagation alone cannot certify the minimum."""
from cosinus import *
def finish(M,U,p,q,D):
    nodes=0
    def dfs(B):
        nonlocal nodes
        nodes+=1
        while True:
            sizes=sum(map(len,B))
            if any(not v for v in B):return
            known={i:next(iter(v)) for i,v in enumerate(B) if len(v)==1}
            taken=set(known.values())
            if len(taken)<len(known):return
            for i,v in enumerate(B):
                if i not in known:v.difference_update(taken)
            for E in U:
                F=[(known[i],known[j]) for i,j in E if i in known and j in known]
                if not F:continue
                for a,(x,y) in enumerate(F):
                    if not pass_all(M,F[:a],x,y,p,q):return
                for i,j in E:
                    if i in known and j in known:continue
                    V=[(x,y) for x in B[i] for y in B[j] if x!=y and pass_all(M,F,x,y,p,q)]
                    if not V:return
                    B[i]={x for x,y in V};B[j]={y for x,y in V}
            if sizes==sum(map(len,B)):break
        if not all(B):return
        if len(known)==64:
            if any(i!=j for i,j in known.items()):return tuple(known[i] for i in range(64))
            return
        _,i=min((len(g),i) for i,g in enumerate(B) if len(g)>1)
        for j in sorted(B[i],key=lambda j:(j==i,j)):
            C=[g.copy() for g in B];C[i]={j}
            u=dfs(C)
            if u:return u
    alt=dfs(D)
    return nodes,alt
def main():
    H=[]
    C=group(read('droits'),'model','face')
    skip={(int(r['model']),int(r['face']),r['test']) for r in read('cosinus') if r['unresolved']=='1'}
    for (t,k),X,Z,y in tables():
        if t==2:continue
        for tag in ('all','weak'):
            if (t,k,tag) not in skip:continue
            G=[set(parse(r['allowed'])) for r in C[str(t),str(k)]]
            M=matrix(X);U=[e for e in directions(Z).values() if len(e)>1]
            p,q=score(M,U) if tag=='all' else (-1,4)
            D=propagated(M,U,G,p,q,True)
            nodes,alt=finish(M,U,p,q,D)
            if alt:
                assert len(set(alt))==64 and all(j in G[i] for j,i in enumerate(alt))
                a,b=score(M,[[(alt[i],alt[j]) for i,j in E] for E in U])
                assert a*q>=b*p
            H.append(dict(model=t,face=k,test=tag,nodes=nodes,unique=int(not alt),other=string(alt) if alt else ''))
            print(t,k,tag,nodes,int(not alt),flush=True)
    emit('fins',H)
if __name__=='__main__':main()
