"""C206. Eliminate arbitrary functions of any two signed counts by finite contrasts."""
from data206 import *
def enc(x):return ' '.join(map(str,x))
def axes(c):
    # axis 0 = total approvals. Positive sign on first bit, up to complementation.
    V=np.c_[np.ones(64,int),1-2*((np.arange(64)[:,None]>>np.arange(6))&1)]
    Z=(((2*c.X-1)[:,None,:]*V[None,:,:])>0).sum(2)
    B=((2*c.X-1)*[signs(t) for t in c.train]<0).sum(1)
    k,=np.where((Z==B[:,None]).all(0))[0]
    assert k==35 and (Z[:,0]==c.X.sum(1)).all()
    return Z
def faces(c):
    # Three unordered nonempty disjoint bit switches. Start at the smallest history.
    H=[]
    for a in range(1,128):
        for b in range(a+1,128):
            if a&b:continue
            for z in range(b+1,128):
                if z&(a|b):continue
                for i in range(128):
                    if min(i^a,i^b,i^z)<i:continue
                    H.append([i,i^a^b,i^a^z,i^b^z,i^a,i^b,i^z,i^a^b^z])
    assert len(H)==(4**7-3*3**7+3*2**7-1)*16//6
    U=np.array(H)
    # Eliminate every monomial of degree <=2. Eliminate the extra 036 term as well.
    def diff(Y):return Y[U[:,:4]].sum(1)-Y[U[:,4:]].sum(1)
    assert (diff(c.X)==0).all()
    for i,j in choose(range(7),2):assert not diff(c.X[:,i]*c.X[:,j]).any()
    return U[diff(c.X[:,0]*c.X[:,3]*c.X[:,6])==0]
def signed_levels(M,F):
    # If all four sorted margins in one parity class strictly dominate the other,
    # any order-preserving score must give larger sum on that class.
    x=np.sort(M[F[:,:4]],axis=1)-np.sort(M[F[:,4:]],axis=1)
    return np.maximum(x.min(1),-x.max(1))
def pairs():
    return np.array([(a,b) for a in range(64) for b in range(a,64)],dtype=int).T
def cover(Z,F):
    # Within each switch, any two counts must BOTH remain fixed to kill a joint function.
    # Encode unchanged axes as 64-bit masks, one per switch.
    mark=Z[F[:,0],None,:]==Z[F[:,4:7]]
    return np.packbits(mark,axis=2,bitorder='little').copy().view('<u8').reshape(-1,3)
def solve(scores,masks):
    a,b=pairs()
    got=np.full(len(a),-1,int)
    todo=np.arange(len(a))
    active=(scores>0)&(masks!=0).any(1)
    seq=np.flatnonzero(active)
    for k in seq[np.argsort(-scores[seq],kind='stable')]:
        u,v=a[todo].astype('uint64'),b[todo].astype('uint64')
        ok=np.zeros(len(u),bool)
        for mask in masks[k]:
            if mask:ok|=((mask>>u)&(mask>>v)&1)!=0
        got[todo[ok]]=k
        todo=todo[~ok]
        if not len(todo):break
    strength=np.where(got>=0,scores[got],0)
    return got,strength
def witness(Z,F,k,M):
    h=F[k]
    a=sorted(h[:4],key=lambda t:M[t]);b=sorted(h[4:],key=lambda t:M[t])
    if M[a[0]]<M[b[0]]:a,b=b,a
    assert (M[a]>M[b]).all()
    return a,b,min(M[a]-M[b])
def main():
    H=[];W=[];L=[];P=[]
    C=cubes()
    Z=axes(C[0]);F=faces(C[0]);masks=cover(Z,F)
    a,b=pairs();pair=(a!=b);real=int(np.where((a==0)&(b==35))[0][0])
    # Negative and positive controls before data.
    fake=Z[:,0]**3-Z[:,35]**4+7*C[0].X[:,0]*C[0].X[:,3]*C[0].X[:,6]
    assert solve(signed_levels(fake,F),masks)[0][real]==-1
    k0=next(k for k,(_,z) in enumerate(zip(F,masks)) if any((int(t)&1) and (int(t)>>35&1) for t in z))
    x=np.zeros(128,int);x[F[k0,:4]]=1;x[F[k0,4:]]=-1
    assert solve(signed_levels(x,F),masks)[1][real]==2
    print(len(F),'third differences after 036 control')
    for c in C:
        assert np.array_equal(axes(c),Z)
        scores=signed_levels(c.M,F)
        for q in range(16):
            sel,s=solve(scores[:,q],masks)
            both=np.where(pair)[0]
            nz=sorted(set(sel)-{-1})
            H.append(dict(model=c.key,q=q,scale=c.scale,faces=len(F),directional=int((scores[:,q]>0).sum()),
                     single=int(sum(s[~pair]>0)),duo=int(sum(s[pair]>0)),actual=fmt(s[real]/c.scale),
                     min_single=fmt(min(s[~pair])/c.scale),min_duo=fmt(min(s[pair])/c.scale),
                     worst_pair=enc([a[both[s[pair].argmin()]],b[both[s[pair].argmin()]]]),ncert=len(nz)))
            for k in nz:
                u,v,gap=witness(Z,F,k,c.M[:,q])
                W.append(dict(model=c.key,q=q,face=k,higher=enc(u),lower=enc(v),gap=gap,scale=c.scale,
                         covers_real=int(sel[real]==k)))
            if np.any(sel<0):
                L.append(dict(model=c.key,q=q,missing=int(sum(sel<0)),first=enc(f'{i}-{j}' for i,j in list(zip(a[sel<0],b[sel<0]))[:12])))
            for v in [0,35]:
                row=sel[(a==v)&(b==v)][0]
                P.append(dict(model=c.key,q=q,axis=v,face=row,pointwise=int(row>=0)))
        print(c.key,'duos per text',[h['duo'] for h in H if h['model']==c.key],flush=True)
    write('couverture',H);write('certificats',W);write('restants',L);write('simples',P)
if __name__=='__main__':main()
