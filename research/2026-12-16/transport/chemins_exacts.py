"""C211. How many whole intermediary banks may be removed adversarially?"""
from extension import *
from collections import Counter
def status(V):
    # Reindex by truth ONLY to check the candidate. A nonidentity permutation
    # wins after the unit off-diagonal bonus iff truth was tied or beaten.
    n=len(V);I=np.arange(n)
    d=np.diag(V)
    r=V.copy();np.fill_diagonal(r,-1)
    if np.all(d>r.max(1)):return 0,None
    p=match(-(n+1)*V+np.eye(n,dtype=int))
    if np.array_equal(p,I):return 1,None
    assert (V[I,p]-d).sum()>=0
    return 2+int((V[I,p]-d).sum()>0),p
def main():
    H=[];W=[];Z=[];rng=np.random.default_rng(4137)
    assert status(np.ones((4,4),dtype=int))[0]==2
    assert status(np.array([[2,3],[0,2]]))[0]==1
    for kind,seed,n,g,ref in work():
        if len(g)<3:continue
        X={v:rng.permutation(n) for v in g}
        if kind!='train9':continue
        P={}
        for u,v in itertools.permutations(g,2):
            A=polar(g[u][X[u]],9);Y=g[v][X[v]]
            P[u,v]=match(-Y@A.T)
        for u,v in itertools.combinations(g,2):
            truth=np.argsort(X[u])[X[v]]
            cand=lambda i,j:[P[i,j],np.argsort(P[j,i])]
            names=[a for a in g if a not in [u,v]]
            m=len(names);F=[]
            for w in names:
                K=np.zeros((n,n),dtype=int)
                for a,b in itertools.product(cand(u,w),cand(w,v)):K[np.arange(n),a[b]]+=1
                F.append(K[:,truth])
            V=np.zeros((n,n),dtype=int);prev=0;worst=0;counts=Counter()
            key=dict(seed=seed,n=n,u=u,v=v,m=m)
            witness=None
            for z in range(1,1<<m):
                k=z^(z>>1);i=(k^prev).bit_length()-1
                V+=F[i] if k>>i&1 else -F[i]
                prev=k
                c,p=status(V)
                counts[k.bit_count(),c]+=1
                if c>=2 and k.bit_count()>worst:
                    worst=k.bit_count()
                    witness=dict(**key,kept=worst,banks=' '.join(k0 for j,k0 in enumerate(names) if k>>j&1),status=c,
                       alternative=' '.join(map(str,p)),gain=int((V[np.arange(n),p]-np.diag(V)).sum()))
            if witness:W.append(witness)
            H.append(dict(**key,full_unique=counts[m,0]+counts[m,1],best_guarantee=worst+1,max_fail=worst))
            for k in range(1,m+1):
                assert sum(counts[k,x] for x in range(4))==math.comb(m,k)
                Z.append(dict(**key,kept=k,row=counts[k,0],joint=counts[k,1],tie=counts[k,2],beaten=counts[k,3]))
    write('garanties',H);write('demontage',W);write('sous_groupes',Z)
    for k,G in group(H,'n','seed').items():
        print(k,len(G),sum(r['full_unique'] for r in G),Counter(r['best_guarantee'] for r in G))
if __name__=='__main__':main()
