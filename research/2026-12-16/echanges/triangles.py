"""Use ONE partition of seven examples. Remove only the two examples under comparison from its blocks."""
from groupes import *
def split(n):
    return tuple(sum(1<<j for j in range(i,n,3)) for i in range(3))
def restrict(p,i,j):
    return tuple(sorted(x&~(1<<i|1<<j) for x in p if x&~(1<<i|1<<j)))
def setup():
    C,H,W=design()
    P=list(partitions(list(range(7))))
    F=next(u for u,p in enumerate(P) if set(p)==set(split(7)))
    assert len(P)==877
    Z=[]
    for j,(a,b) in enumerate(C):
        ids={tuple(sorted(s)):i for i,s in enumerate(H[j])}
        Z.append([ids[restrict(p,a,b)] for p in P])
    T=list(choose(range(7),3))
    ix=np.array([[C.index((a,b)),C.index((b,c)),C.index((a,c))] for a,b,c in T])
    return C,H,W,P,F,np.array(Z),T,ix
def edges(A,Z,ix):
    V=A[np.arange(len(Z))[:,None],Z].T
    return V[:,ix]*np.array([1,1,-1])
def strength(V):
    return np.maximum(V.min(-1),-V.max(-1))
def orient(v):
    return 1 if min(v)>=-max(v) else -1
def main():
    C,H,W,P,F,Z,T,ix=setup()
    R=[];E=[];S=[]
    for key,c,ids in levels():
        M,d,u,wrong=records(c,ids)
        for channel,Y in gate(M,u):
            J=values(Y,W)
            U=values((u==0).astype(int),abs(W))
            for tag,mask in [('all',np.ones(16,bool)),('wrong',wrong),('right',~wrong)]:
                A=J[:,:,mask].sum(-1)
                V=edges(A,Z,ix)
                B=np.max(np.abs(edges(U[:,:,mask].sum(-1),Z,ix)),axis=-1)
                assert not V[[0,-1]].sum(-1).any()
                E0=strength(V)
                n=UNIT*int(mask.sum())*(d if channel=='margin' else 1)
                sel=np.unravel_index(E0.argmax(),E0.shape)
                f=int(E0[F].argmax())
                R.append(dict(model=key,channel=channel,advice=tag,fixed=int((E0[F]>0).sum()),
                    global_groups=int((E0>0).any(1).sum()),triples=int((E0>0).any(0).sum()),total=int((E0>0).sum()),
                    clean=int(((B==0)&(E0>0)).sum()),den=n,fixed_best=int(E0[F,f]),global_best=int(E0[sel])))
                if tag=='wrong':print(key,channel,*list(R[-1].values())[3:])
                for label0,(j,k) in [('fixed',(F,f)),('global',sel)]:
                    a,b,g=T[k];v=V[j,k]
                    E.append(dict(model=key,channel=channel,advice=tag,rule=label0,groups=label(P[j]),a=a,b=b,c=g,
                        ab=int(v[0]),bc=int(v[1]),ca=int(v[2]),den=n,score=int(E0[j,k]),clean=int(B[j,k]==0)))
            for q in range(16):
                V=edges(J[:,:,q],Z,ix)
                B=np.max(np.abs(edges(U[:,:,q],Z,ix)),axis=-1)
                s=strength(V)
                j,k=np.unravel_index(s.argmax(),s.shape)
                S.append(dict(model=key,channel=channel,q=q,wrong=int(wrong[q]),fixed=int((s[F]>0).sum()),total=int((s>0).sum()),
                    clean=int(((B==0)&(s>0)).sum()),groups=label(P[j]),triple=''.join(map(str,T[k])),best=int(s[j,k]),den=UNIT*(d if channel=='margin' else 1)))
    write('triangles',R);write('cycles',E);write('seuls',S)
if __name__=='__main__':main()
