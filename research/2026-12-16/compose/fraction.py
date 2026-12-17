"""C213. Exact rational brackets for breakdown even after refitting the weak contrast."""
from inverse213 import *
from opposition import annihilate
from commun213 import rnd
def grid(H,b,x,paired=False):
    modes=[0,3] if paired else [0,1,2,3]
    S=[(i,k) for i in range(len(H)) for k in modes]
    A=[[x.numerator*(int(v)-int(u))+x.denominator*int(u) for u,v in zip(H[i,b],H[i,k])] for i,k in S]
    return np.array(A,dtype=object),S
def cert(H,b,x,paired=False):
    A,S=grid(H,b,x,paired)
    n,m=A.shape
    for i,a in enumerate(A):
        if not any(a):return 'zero',[S[i]],[1]
    B=A.astype(float)
    _,s,V=np.linalg.svd(B,full_matrices=False)
    P=(V.T/s)*10
    q=B@P
    # max_j min_i (q j)_i, with box constraints, bounded
    p=linprog(np.r_[np.zeros(m),-1.],A_ub=np.c_[-q,np.ones(n)],b_ub=np.zeros(n),bounds=[(-1.,1.)]*m+[(None,None)],method='highs-ds',
            options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
    if p.success:
        z=P@p.x[:m];z/=max(abs(z).max(),1.e-70)
        for k in [42,60,78]:
            v=[round(a*(2**k)) for a in z]
            if min(A@v)>0:return 'positive',[],v
        h=np.flatnonzero(p.ineqlin.marginals < -1e-10)
        if len(h) and len(h)<=m+1:
            w=annihilate(A[h].T)
            if w and not any(A[h].T@w):return 'zero',[S[i] for i in h],w
    for seed in range(5):
        d=linprog(np.random.default_rng(seed+713).random(n),A_eq=np.vstack([q.T,np.ones(n)]),
                  b_eq=np.r_[np.zeros(m),1.],bounds=(0,None),method='highs-ds',options={'primal_feasibility_tolerance':1e-9})
        if d.success:
            h=np.flatnonzero(d.x>1e-11)
            w=annihilate(A[h].T)
            if w and not any(A[h].T@w):return 'zero',[S[i] for i in h],w
    raise AssertionError(('unverified rational',b,x))
def pack(b,x,paired,obj):
    s,h,v=obj
    return dict(base=b,d=x,approx=rnd(x),paired=int(paired),state=s,
        support=' '.join(str(i)+'.'+str(k) for i,k in h),values=' '.join(map(str,v)))
def main():
    H=directions()
    assert np.array_equal(H[:,0]+H[:,3],H[:,1]+H[:,2])
    z=np.array([[[1,0],[1,1],[0,0],[0,1]],[[0,1],[-1,0],[0,1],[-1,0]]])
    assert cert(z,0,F(0))[0]=='positive' and cert(z,0,F(1))[0]=='zero'
    T=[];L=[]
    for b in (0,3):
        for paired in (True,False):
            lo,hi=F(0),F(1)
            u=cert(H,b,lo,paired);v=cert(H,b,hi,paired)
            assert u[0]=='positive'
            if v[0]=='positive':
                T.append(pack(b,hi,paired,v));print(b,paired,'robust to one',flush=True);continue
            for n in range(24):
                m=(lo+hi)/2
                t=cert(H,b,m,paired)
                if t[0]=='positive':lo=m;u=t
                else:hi=m;v=t
            print(b,paired,'range',float(lo),float(hi),v[1],flush=True)
            T.extend([pack(b,lo,paired,u),pack(b,hi,paired,v)])
            # Merge the certificate for each context into a single realization.
            W=np.zeros((32,4),dtype=object)
            for (i,k),w in zip(v[1],v[2]):W[i,k]=w
            R=[]
            for i,w in enumerate(W):
                if not sum(w):continue
                a=sum(F(t,sum(w))*hi for k,t in enumerate(w) if (k^b)&2)
                c=sum(F(t,sum(w))*hi for k,t in enumerate(w) if (k^b)&1)
                assert max(a,c)<=hi and (not paired or a==c)
                R.append((sum(w),i,a,c))
                L.append(dict(base=b,paired=int(paired),i=i,positive=a,negative=c,weight=sum(w)))
            for j in range(16):
                assert sum(n*(int(H[i,b,j])+a*int(H[i,b^2,j]-H[i,b,j])+c*int(H[i,b^1,j]-H[i,b,j])) for n,i,a,c in R)==0
    emit('bords',T);emit('listes',L)
if __name__=='__main__':main()
