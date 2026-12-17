"""C209. Exact deletion radius for the largest ratio, with and without matching."""
from explore import *
# Each mask lists the survivors by index. The solver checks that no larger
# subset can fail. The --discover option does not use a witness to prune.
SEEDS=[[0x14292942294242944294942894282800,0x50a00010000440c08302010200001122],
       [0xf7fffffbfffeffffd7fff5fff7f3fdfe]*2]
def clique(T,G,matching,seed=0,universe=ALL):
    # A spurious gap that follows a rival v must be strictly greater than
    # min(G)/max(T). The target boundary is earlier in ties.
    bot=G[0][0];top=T[-1][0]
    assert bot>top>0
    dist={m:v for v,m in T+G}
    def actual(A,v):
        # A matching restriction admits the cut at v iff its next ratio
        # beats the true boundary. A still larger eligible gap also implies failure.
        t=max((x for x,m in T if m&A==m),default=0)
        if not t:return False
        d=[dist[1<<e|1<<f] for e,f in itertools.combinations(bits(A),2)]
        botA=min(x for x in d if x>top)
        return min(x for x in d if x>v)*t>botA*v
    best=seed.bit_count();nodes=0;leaders=[(best,None,seed)];potential=0
    graph=[universe^(1<<k) for k in range(128)]
    far=[0]*128
    def edge(A,m):
        u=m&-m;g=m-u
        A[u.bit_length()-1]^=g;A[g.bit_length()-1]^=u
    for _,m in G:edge(far,m)
    hi=0
    for z,(v,p) in enumerate(G):
        if G[-1][0]*top<=v*bot:break
        assert z==0 or G[z-1][0]<v
        # The new lower endpoint is no longer in the forbidden annulus.
        if hi>z:edge(graph,p)
        else:
            assert hi==z
            edge(far,p);hi+=1
        while hi<len(G) and G[hi][0]*top<=v*bot:
            edge(graph,G[hi][1]);edge(far,G[hi][1]);hi+=1
        i,j=bits(p)
        U=graph[i]&graph[j]
        if matching:U&=far[i]&far[j]
        if U.bit_count()+2<=best:continue
        remote=far[i]&U
        # With bot/top > 4 a far edge implies that at least one endpoint
        # is remote from i (Euclidean triangle inequality).
        assert bot>4*top
        if not remote:continue
        potential+=1
        def search(P,A):
            nonlocal best,nodes
            nodes+=1
            if not (P|A)&remote:return
            size=A.bit_count()
            if size>best and A&remote and (any(A&m==m for _,m in T) if seed else actual(A,v)):
                best=size;leaders.append((best,z,A))
            if size+P.bit_count()<=best:return
            # Greedy proper colouring bounds a clique by its number of colours.
            if matching:
                Q=P;k=0;cap=size
                while Q and cap<=best:
                    avail=Q;freq=0
                    while avail:
                        u=avail&-avail;e=u.bit_length()-1
                        Q^=u;avail&=~(far[e]|u);freq+=1
                    cap+=min(freq,2)
                if cap<=best:return
            Q=P;l=[];k=0
            while Q:
                k+=1;avail=Q
                while avail:
                    u=avail&-avail;e=u.bit_length()-1
                    Q^=u;avail&=~(graph[e]|u)
                    l.append((k,u,e))
            for k,u,e in reversed(l):
                if size+k<=best:return
                Y=P&graph[e]
                if matching:
                    near=A&~far[e]
                    if near.bit_count()>1:
                        P^=u;continue
                    if near:Y&=far[e]&far[near.bit_length()-1]
                search(Y,A|u);P^=u
        search(U,p)
    return best,nodes,potential,leaders
def evaluate(T,G,B,matching):
    t=[(v,m) for v,m in T if m&B==m]
    g=[(v,m) for v,m in G if m&B==m]
    assert t and g
    n=len(t)
    Z=t+g;idx=0;used=0
    for i,((x,m),(y,_)) in enumerate(zip(Z,Z[1:]),1):
        if matching and used&m:break
        used|=m
        if idx==0 or y*Z[idx-1][0]>x*Z[idx][0]:idx=i
    return dict(targets=n,rivals=len(g),predicted=idx,TP=min(n,idx),FP=max(0,idx-n),FN=max(0,n-idx),
                true_left=t[-1][0],true_right=g[0][0],chosen_left=Z[idx-1][0],chosen_right=Z[idx][0])
def lost(T,G):
    a=G[0][0];b=T[-1][0]
    # One missing history can break only one true edge. Every edge between
    # the proposed left target and the required ratio has to disappear.
    assert len(set(m for v,m in T))==32
    assert len(set(j for v,m in T for j in bits(m)))==64
    return min([sum(v<z and z*b<v*a for z,_ in T) for v,_ in T if v*a<=b*b]+[128])
def main():
    # A true boundary ratio of 5 loses against a later ratio of 9.
    assert evaluate([(1,3)],[(5,12),(45,5)],15,False)['FP']==1
    assert evaluate([(1,3)],[(5,5),(45,12)],15,True)['FP']==0
    W=[]
    for b in [1,0]:
        T,G=init(b)
        for matching in [False,True]:
            assert evaluate(T,G,ALL,matching)['predicted']==32
            seed=SEEDS[b][int(matching)]
            assert evaluate(T,G,seed,matching)['FP']>0
            cap,nodes,seen,L=clique(T,G,matching,0 if '--discover' in sys.argv else seed)
            assert cap==seed.bit_count()
            B=L[-1][-1];info=evaluate(T,G,B,matching)
            lb=lost(T,G)
            print(b,matching,cap,nodes,seen,lb,info,flush=True)
            assert info['FP']>0 and 128-cap<=lb and B.bit_count()==cap
            W.append(dict(bank=['sgd','adam'][b],matching=int(matching),early_min=lb,late_min=128-cap,
                    vertices=B.bit_count(),candidates=seen,nodes=nodes,deleted=' '.join(map(str,bits(ALL^B))),**info))
    if '--discover' not in sys.argv:write('suppressions',W)
if __name__=='__main__':main()
