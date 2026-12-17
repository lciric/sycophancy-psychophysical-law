"""C214. Exact set of common positive gains matching all arm counts without any role-specific pressure."""
from totaux import *
def ordered(x):
    k=[0]+sorted(set(v for v in x if v>0))
    return [(tuple(int(v>t) for v in x),t,h) for t,h in zip(k,k[1:]+[None])]
def combos(x,y):
    # For threshold s in [a,b), q*s in [c,d). Project out s.
    H=[]
    for u,a,b in ordered(x):
        for v,c,d in ordered(y):
            l=F(c,b) if b else F(0)
            h=F(d,a) if a and d else None
            if h is None or h>l:H.append((u+v,l,h,a,b,c,d))
    return H
def task(l,reverse=False):
    a,b=[read214(m,l) for m in ['sft','rlvr']]
    if reverse:a,b=b,a
    Y=[u+v for (_,u),(_,v) in zip(a,b)]
    Q=tuple(map(sum,zip(*Y)))
    V=[[z for z in combos(x,y) if all(u<=v for u,v in zip(z[0],Q))] for (x,_),(y,_) in zip(a,b)]
    return Q,V,Y
def key(S):return sum(u<<(6*i) for i,u in enumerate(S))
def region(Q,V,K):
    # Counts in base 64, at most 48 observations. Test only coordinates incremented by a transition.
    end=key(Q)
    full=(1<<(2*len(K)))-1
    J={q:i for i,q in enumerate(K)}
    T={0:full};peak=0
    for G in V:
        P={}
        for v,l,h,*_ in G:
            t=key(v)
            # point atoms at even indices and intervening open intervals at odd indices
            mask=((1<<(2*J[h]))-1 if h is not None else (1<<(2*len(K)))-1)^((1<<(2*J[l]+1))-1)
            mask &= ALL
            if not mask:continue
            bad=[(6*i,u) for i,(u,c) in enumerate(zip(Q,v)) if c]
            for k,old in T.items():
                m=old&mask
                if m and not any((k>>p)&63==cap for p,cap in bad):
                    P[k+t]=P.get(k+t,0)|m
        T=P;peak=max(peak,len(P))
    return T.get(end,0),peak
def intervals(M,K):
    V=[];i=0
    while i<2*len(K):
        if not (M>>i)&1:i+=1;continue
        j=i+1
        while j<2*len(K) and (M>>j)&1:j+=1
        assert i%2==1 and j%2==0
        V.append((K[i//2],K[j//2] if j//2<len(K) else None))
        i=j
    return V
def witness(Q,V,Y,q):
    P={0:(0,())}
    for G,y in zip(V,Y):
        W={}
        for v,l,h,a,b,c,d in G:
            if l>=q or h is not None and h<=q:continue
            t=key(v);z=dist(v,y);s=max(F(a),F(c)/q)
            bds=[e for e in [b,F(d)/q if d is not None else None] if e is not None]
            s=(s+min(bds))/2 if bds else s+1
            assert a<s and (b is None or s<b) and c<s*q and (d is None or q*s<d)
            bad=[(6*i,u) for i,(u,c0) in enumerate(zip(Q,v)) if c0]
            for k,(e,L) in P.items():
                if any((k>>p)&63==cap for p,cap in bad):continue
                if k+t not in W or e+z<W[k+t][0]:W[k+t]=(e+z,L+(s,))
        P=W
    return P[key(Q)]
def main():
    global ALL
    H=[];W=[]
    for rev in [False,True]:
        B={l:task(l,rev) for l in ['fr','en']}
        K=sorted({F(0),F(1)}|{t for Q,V,Y in B.values() for g in V for _,a,b,*_ in g for t in (a,b) if t is not None})
        ALL=(1<<(2*len(K)))-1
        R=ALL
        for l,(Q,V,Y) in B.items():
            z,peak=region(Q,V,K)
            R &= z
            assert bool((z>>(K.index(1)*2))&1)==(l=='en')
            for x,y in intervals(z,K):H.append(dict(rev=int(rev),lang=l,lo=x,hi=y or 'inf',peak=peak))
        ok=intervals(R,K);print(rev,len(K),ok,flush=True)
        for x,y in ok:H.append(dict(rev=int(rev),lang='both',lo=x,hi=y or 'inf',peak=''))
        if not rev:
            E=ok
            for x,y in ok:
                q=next(F(j,i) for i in range(1,100000) for j in [int(x*i)+1] if y is None or F(j,i)<y)
                for l,(Q,V,Y) in B.items():
                    e,S=witness(Q,V,Y,q)
                    a,b=[read214(m,l) for m in ['sft','rlvr']]
                    pred=[tuple(int(t>s) for t in u)+tuple(int(t>q*s) for t in v) for (u,_),(v,_),s in zip(a,b,S)]
                    assert tuple(map(sum,zip(*pred)))==Q and sum(dist(g,z) for g,z in zip(pred,Y))==e
                    W.append(dict(lang=l,q=q,loss=e,shifts=' '.join(str(s/U) for s in S)))
        else:
            assert [(F(1)/r if r is not None else 0,F(1)/p if p else None) for p,r in reversed(E)]==ok
    emit('rapport',H)
    if W:emit('meme_pression',W)
if __name__=='__main__':main()
