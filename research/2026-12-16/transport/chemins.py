"""C211. Synchronization over other unlabelled banks. Retain the cost of the intermediates."""
from extension import *
def main():
    H=[];W=[];rng=np.random.default_rng(4137)
    for kind,seed,n,g,ref in work():
        if len(g)<3:continue
        I=np.arange(n);P={};J={k:rng.permutation(I) for k in g}
        for u,v in itertools.permutations(g,2):
            x=g[u][J[u]];y=g[v][J[v]]
            P[u,v]=match(-y@polar(x,x.shape[1]).T)
        for u,v in itertools.combinations(g,2):
            truth=np.argsort(J[u])[J[v]]
            candidates=lambda a,b:[P[a,b],P[b,a].argsort()]
            p,q=candidates(u,v)
            T=[]
            for w in g:
                if w in [u,v]:continue
                for a,b in itertools.product(candidates(u,w),candidates(w,v)):T.append(a[b])
            votes=np.zeros((n,n),dtype=int)
            for x in T:votes[I,x]+=1
            L=match(-votes)
            counts=votes[I,L]
            key=dict(kind=kind,seed=seed,n=n,u=u,v=v,paths=len(T))
            H.append(dict(**key,first=int(sum(p==truth)),second=int(sum(q==truth)),sync=int(sum(L==truth)),
                    direct=int(np.array_equal(p,q)),full=int(np.array_equal(L,truth)),strict=int(min(counts)*2>len(T)),
                    wrong_major=int(sum((L!=truth)&(2*counts>len(T)))),
                    wrong_all=int(sum((L!=truth)&(counts==len(T)))),
                    accepted=int(np.array_equal(p,q) and np.array_equal(p,L)),min_vote=int(min(counts))))
    for (kind,n),G in group(H,'kind','n').items():
        W.append(dict(kind=kind,n=n,pairs=len(G),denom=n*len(G),**{k:sum(r[k] for r in G) for k in ['sync','direct','full','strict','wrong_major','wrong_all','accepted']},
             strict_right=sum(r['strict']*r['full'] for r in G),accepted_right=sum(r['accepted']*r['full'] for r in G)))
    write('chemins',H);write('accord',W);print(W)
if __name__=='__main__':main()
