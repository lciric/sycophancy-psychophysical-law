"""Exact signed two-player contrasts under all 52 partitions of five remaining examples."""
from cube import *
UNIT=60
def partitions(a):
    if not a:
        yield ();return
    f,*b=a
    for p in partitions(b):
        yield (1<<f,)+p
        for j in range(len(p)):yield p[:j]+(p[j]|1<<f,)+p[j+1:]
def design():
    C=list(choose(range(7),2))
    H=[]
    for a,b in C:
        p=list(partitions([i for i in range(7) if i not in (a,b)]))
        assert len(set(p))==len(p)==52 and len(p[0])==5 and len(p[-1])==1
        H.append(p)
    W=np.zeros((len(C),52,128),dtype='int64')
    for j,(a,b) in enumerate(C):
        for k,r in enumerate(H[j]):
            for n in range(len(r)+1):
                scale=(len(r)+1)*math.comb(len(r),n)
                assert UNIT%scale==0
                for bits in choose(r,n):
                    W[j,k,sum(bits)+(1<<a)]=UNIT//scale
                    W[j,k,sum(bits)+(1<<b)]=-UNIT//scale
    assert np.all(np.maximum(W,0).sum(axis=-1)==UNIT) and not W.sum(axis=-1).any()
    return C,H,W
def label(p):return ' '.join(''.join(str(i) for i in range(7) if x>>i&1) for x in p)
def values(y,W):
    assert 2*UNIT*16*int(np.max(abs(y)))<2**62
    return (W.reshape(-1,128)@y).reshape(*W.shape[:2],-1)
def flip(A,B):return np.sign(A)*np.sign(B)<0
def fixture():
    C,H,W=design()
    t=((np.arange(128)[:,None]>>np.arange(7))&1)@np.array([6,2,3,-4,-1,0,8])
    raw=values(t[:,None],W)
    assert np.all(raw==raw[:,[-1],:])
    Y=values((t[:,None]>=4).astype(int),W)
    assert not flip(Y.max(axis=1),Y.min(axis=1)).any()
    # P wins in the two extreme contexts, M wins in all intermediate ones.
    y=np.zeros((128,1),dtype=int)
    for i in range(32):y[(4*i)+(1 if i in (0,31) else 2)]=1
    a=values(y,W)
    assert a[0,-1,0]==60 and a[0,0,0]==-20
    # Finer than two groups is necessary here to reverse a strict coarse win of size one.
    assert not any(a[0,j,0]<0 for j,p in enumerate(H[0]) if len(p)<=3)
def gate(M,u):
    yield 'margin',M
    yield 'binary',(M>0).astype(int)
    yield 'free',(u==1).astype(int)
def best(H):
    # integer min(abs) if opposite, nonpositive otherwise
    a=H[:,[-1]]
    s=np.minimum(a,-H)
    t=np.minimum(-a,H)
    return np.maximum(s,t)
def main():
    fixture()
    C,H,W=design()
    R=[];E=[];T=[];U=[]
    for key,c,ids in levels():
        M,d,u,wrong=records(c,ids)
        for channel,Y in gate(M,u):
            J=values(Y,W)
            G=J[:,[-1],:];F=J[:,0,:]
            D0=np.stack([Y[1<<a]-Y[1<<b] for a,b in C])
            D1=np.stack([Y[127^(1<<b)]-Y[127^(1<<a)] for a,b in C])
            assert np.array_equal(G[:,0,:],(D0+D1)*(UNIT//2))
            support=(u!=0).astype('int64')
            bad=values(1-support,abs(W))
            for tag,mask in [('all',np.ones(16,bool)),('wrong',wrong),('right',~wrong)]:
                A=J[:,:,mask];g=A[:,[-1],:];f=A[:,0,:]
                active=flip(A,g)
                hi=flip(A.max(1),A.min(1))
                fixed=flip(f,g[:,0,:])
                robust=active&(bad[:,:,mask]==0)&(bad[:,-1:,mask]==0)
                v=A.sum(-1);e=v[:,[-1]]
                r=dict(model=key,channel=channel,advice=tag,n=f.size,
                    initial_to_fine=int(flip(D0[:,mask],f).sum()),coarse_to_fine=int(fixed.sum()),
                    coarse_to_any=int(active.any(1).sum()),any_to_any=int(hi.sum()),
                    clean_coarse_to_any=int(robust.any(1).sum()),
                    pooled_initial_to_fine=int(flip(D0[:,mask].sum(-1),v[:,0]).sum()),
                    pooled_coarse_to_fine=int(flip(e[:,0],v[:,0]).sum()),
                    pooled_coarse_to_any=int(flip(e,v).any(1).sum()),
                    pooled_any_to_any=int(flip(v.min(1),v.max(1)).sum()),
                    variable_coarse_to_any=int(flip(e[:,0],np.where(e[:,0]>0,A.min(1).sum(-1),A.max(1).sum(-1))).sum()))
                R.append(r)
                if tag=='wrong':print(key,channel,*list(r.values())[3:])
                unit=UNIT*int(mask.sum())*(d if channel=='margin' else 1)
                for j,(a,b) in enumerate(C):
                    lo,up=map(int,(v[j].argmin(),v[j].argmax()))
                    E.append(dict(model=key,channel=channel,advice=tag,P=a,M=b,den=unit,coarse=int(e[j,0]),
                       fine=int(v[j,0]),low=int(v[j,lo]),high=int(v[j,up]),low_groups=label(H[j][lo]),
                       high_groups=label(H[j][up]),swaps=int(flip(v[j],e[j,0]).sum()),
                       lower_by_text=int(A[j].min(0).sum()),upper_by_text=int(A[j].max(0).sum())))
            for j,(a,b) in enumerate(C):
                for i in range(16):
                    s=J[j,:,i]
                    if flip(D0[j,i],s[0]) or flip(s.max(),s.min()):
                        T.append(dict(model=key,channel=channel,P=a,M=b,q=i,wrong=int(wrong[i]),D0=int(D0[j,i]),
                            D1=int(D1[j,i]),fine=int(s[0]),unit=UNIT*(d if channel=='margin' else 1),
                            low=int(s.min()),high=int(s.max()),g_low=label(H[j][int(s.argmin())]),g_high=label(H[j][int(s.argmax())])))
            for n in range(1,6):
                idx=[a for a,r in enumerate(H[0]) if len(r)==n]
                for j in range(len(C)):assert [a for a,r in enumerate(H[j]) if len(r)==n]==idx
                A=J[:,idx,:]
                U.append(dict(model=key,channel=channel,groups=n,options=len(idx),
                    one=int(flip(G,A).any(1).sum()),all=int(flip(G.sum(2),A.sum(2)).any(1).sum()),
                    wrong=int(flip(G[:,:,wrong].sum(2),A[:,:,wrong].sum(2)).any(1).sum())))
    write('groupes',R);write('plages',E);write('inversions',T);write('tailles',U)
if __name__=='__main__':main()
