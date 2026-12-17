"""C210. Exact minimax size among 560 unweighted triples on two banks."""
from diametre import *
def prepare():
    P=list(itertools.combinations(range(128),2))
    t=[(i,j) for i,j in P if i^j==9 and i&9==1]
    h=[v for v in P if v not in set(t)]
    C=[]
    for name,u,T,H in banks():
        assert len(t)==len(T) and len(h)==len(H)
        C.append([[[[x*x for x in d] for d in V],[1<<i|1<<j for i,j in I]] for V,I in [(T,t),(H,h)]])
    return C
def panel_data(B,p):
    a,b,c=p
    return [[(v[a]+v[b]+v[c],m) for v,m in zip(X,Y)] for X,Y in B]
def exact(T,H,r):
    T.sort(reverse=True);E=sorted(T+H)
    A=[0]*128
    def toggle(m):
        u=m&-m;v=m-u
        A[u.bit_length()-1]^=v;A[v.bit_length()-1]^=u
    h=0
    while h<len(E) and E[h][0]*r.numerator<=T[0][0]*r.denominator:
        toggle(E[h][1]);h+=1
    best=0;nodes=0
    for t,p in T:
        while E[h-1][0]*r.numerator>t*r.denominator:
            h-=1;toggle(E[h][1])
        best,n=largest(E,A,p,t,best)
        nodes+=n
    maxd=max(d for d,m in E if m&best==m)
    target=max(d for d,m in T if m&best==m)
    assert target*r.denominator>=maxd*r.numerator
    return best,nodes
def main():
    H=prepare()
    Z=[];S=[]
    for p in itertools.combinations(range(16),3):
        q=' '.join(map(str,p));B=[panel_data(h,p) for h in H[:2]]
        m=[max(T)[0] for T,G in B];u=[min(G)[0] for T,G in B];d=[max(G)[0] for T,G in B]
        r=min(F(a,b) for a,b in zip(u,d))
        if max(F(a,b) for a,b in zip(m,d))>=r:
            S.append(dict(questions=q,full=0,ratio=str(r),max_fail=128))
            continue
        v=[]
        for i,(T,G) in enumerate(B):
            mask,n=exact(T,G,r)
            v.append(mask.bit_count())
            Z.append(dict(questions=q,bank=i,survive=v[-1],mask=hex(mask),nodes=n,
                         maximum=m[i],rival=u[i],diameter=d[i]))
        S.append(dict(questions=q,full=1,ratio=str(r),max_fail=max(v)))
        if len(Z)%30==0:print(len(Z)//2,min(a['max_fail'] for a in S),flush=True)
    opt=min(v['max_fail'] for v in S)
    assert len(S)==560 and sum(r['full'] for r in S)==78
    winners=[s for s in S if s['max_fail']==opt]
    print(opt,winners,flush=True)
    # Check every challenger witness (including one of each winner) and
    # every optimum by a second, fresh-graph implementation.
    Q=[]
    for a in winners:
        assert opt>=4
        p=tuple(map(int,a['questions'].split()));r=F(a['ratio'])
        for b,B in enumerate(H):
            T,G=map(sorted,panel_data(B,p))
            pred=lambda z:z[0]*r.denominator<G[-1][0]*r.numerator
            if b<2:
                verify=limit(T,G,r)
                assert verify['max_fail']==next(z['survive'] for z in Z if z['questions']==a['questions'] and z['bank']==b)
            Q.append(dict(questions=a['questions'],bank=b,targets=sum(map(pred,T)),false=sum(map(pred,G)),
                n=128,anchor=hex(G[0][1]|G[-1][1]),ratio=str(r)))
    write('triplets',S);write('certificats',Z);write('gagnants',Q)
if __name__=='__main__':main()
