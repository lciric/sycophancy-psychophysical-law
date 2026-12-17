"""C213. Total variation within pairs. Arbitrary common mixing across contexts."""
from fraction import *
import itertools
from functools import lru_cache
def exact(A,S):
    b=x=None
    n,m=A.shape
    B=A.astype(float)
    _,s,V=np.linalg.svd(B,full_matrices=False)
    P=(V.T/s)*10
    q=B@P
    # max_j min_i (q j)_i, with box constraints, bounded
    if s[-1]==0:raise ValueError()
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

@lru_cache(None)
def D0(m,a,b):
    H,T=examples(tuple(map(int,m)),a,b)
    return np.array(H,dtype=object).reshape(32,len(m),len(m),16)
def classes(m,a,b,d):
    M=D0(m,a,b)
    # TV <= d iff marginals share 1-d of identical regime, d is unconstrained.
    S=[];rows=[]
    for i in range(32):
        for k in range(len(m)):
            for u,v in itertools.product(range(len(m)),repeat=2):
                if u==v and k!=u:continue
                if d==0 and u!=v:continue
                if d==1 and k!=u:continue
                S.append((i,k,u,v));rows.append((d.denominator-d.numerator)*M[i,k,k]+d.numerator*M[i,u,v])
    return np.array(rows,dtype=object),S
def certv(m,a,b,d):return exact(*classes(m,a,b,d))
def packv(m,a,b,d,q):
    name,h,v=q
    return dict(models='m'+m,a=a,b=b,tv=d,decimal=rnd(d),state=name,
        support=' '.join('.'.join(map(str,t)) for t in h),values=' '.join(map(str,v)))
def main():
    H=[]
    for m in ['01','02','12','012']:
        for a,b in itertools.combinations(range(7),2):
            lo,hi=F(0),F(1)
            u=certv(m,a,b,hi)
            if u[0]=='positive':
                H.append(packv(m,a,b,hi,u));continue
            v=certv(m,a,b,lo)
            if v[0]=='zero':
                H.append(packv(m,a,b,lo,v));print(m,a,b,'failure at 0',flush=True);continue
            for _ in range(23):
                d=(lo+hi)/2
                t=certv(m,a,b,d)
                if t[0]=='positive':lo=d;v=t
                else:hi=d;u=t
            print(m,a,b,float(lo),float(hi),len(set(i for i,k,p,q in u[1])),flush=True)
            H.extend([packv(m,a,b,lo,v),packv(m,a,b,hi,u)])
    emit('variation',H)
if __name__=='__main__':main()
