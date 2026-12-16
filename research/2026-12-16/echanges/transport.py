"""Rotate objects, not individual letter encodings. Preserve the number of reinforced votes in null histories."""
from triangles import *
def views(A,Z,ix,F):
    # Coarsest must beat a second grouping in one direction, lose in the other.
    a=np.broadcast_to(A[:,[-1]],A.shape)
    M=np.stack([a,-A],axis=2)
    V=edges(A,Z,ix)
    return dict(pairs=M,fine=M[:,:1],cycles=V,types=V[F:F+1])
def select(K):
    s=strength(K)
    j,k=np.unravel_index(s.argmax(),s.shape)
    return int(j),int(k),int(orient(K[j,k]))
def value(K,p):
    return int((K[p[0],p[1]]*p[2]).min())
def main():
    C,H,W,P,F,Z,T,ix=setup()
    R=[];E=[]
    rng=np.random.default_rng(204010)
    for k,c,ids in levels():
        M,d,u,wrong=records(c,ids)
        side=np.arange(16)//2%2
        sizes=[int(sum(wrong&(side==a))) for a in (0,1)]
        assert sizes==[5,3]
        for channel,Y in gate(M,u):
            frozen={}
            totals=defaultdict(list)
            for it in range(64):
                perm=np.arange(128)
                if it:
                    for m in range(8):
                        g=[a for a in range(128) if a.bit_count()==m]
                        perm[g]=rng.permutation(g)
                L=np.column_stack([Y[perm][:,wrong&(side==a)].sum(1) for a in (0,1)])
                X=values(L,W)
                A=[views(X[:,:,a],Z,ix,F) for a in (0,1)]
                for fold in (0,1):
                    for mode,V in A[fold].items():
                        test=A[1-fold][mode]
                        q=select(V)
                        if it==0:
                            frozen[fold,mode]=q
                            j,l,s=q
                            is_cycle=mode in ('cycles','types')
                            elements=T[l] if is_cycle else C[j]
                            blocks=(P[j if mode=='cycles' else F] if is_cycle else H[j][l])
                            R.append(dict(model=k,channel=channel,train=fold,mode=mode,indices=code(elements),
                                groups=label(blocks),orientation=s,den=sizes[fold]*UNIT*(d if channel=='margin' else 1),
                                test_den=sizes[1-fold]*UNIT*(d if channel=='margin' else 1),
                                fit=value(V,q),test=value(test,q),active=int(value(V,q)>0),
                                both=int(min(value(V,q),value(test,q))>0),
                                joint_opt=int(strength(np.concatenate([V,test],axis=-1)).max())))
                        a=frozen[fold,mode]
                        totals[fold,mode].append((value(V,q),value(test,q),value(V,a),value(test,a)))
            for (f,m),v in totals.items():
                a,b,e,h=v[0]
                z=v[1:]
                E.append(dict(model=k,channel=channel,train=f,mode=m,n=len(z),
                    fit=a,test=b,fit_fixed=sum(r>=a for p,q,r,s in z),fit_search=sum(p>=a for p,q,r,s in z),
                    both_fixed=sum(min(r,s)>0 for p,q,r,s in z),both_search=sum(min(p,q)>0 for p,q,r,s in z)))
            print(k,channel,[(m,sum(z['both'] for z in R[-8:] if z['mode']==m)) for m in ('pairs','fine','cycles','types')])
    write('transfert',R);write('leurres',E)
if __name__=='__main__':main()
