"""C206. Signed ordered inequalities in integer arithmetic."""
from data206 import *
def vectors(c,E,d,group):
    for i,j in E:
        yield {(k,):int(v) for k,v in enumerate(d[i]-d[j]) if v}
def verify(c,E,d,group,cert):
    ok,r=cert
    assert type(ok)==int and ok in (0,1)
    if ok:
        w={tuple(a[:-1]):a[-1] for a in r}
        assert all(type(v)==int for v in w.values())
        for z in vectors(c,E,d,group):
            assert sum(w.get(k,0)*v for k,v in z.items())>0
    else:
        t=Counter()
        assert len(r)>0
        for j,k in r:
            assert type(k)==int and k>0 and 0<=j<len(E)
            for x,v in next(vectors(c,[E[j]],d,group)).items():t[x]+=k*v
        assert all(v==0 for v in t.values())
def solve(c,E,d,group):
    if not E:return [1,[]]
    from scipy.optimize import linprog
    from scipy.sparse import coo_matrix,vstack
    ids={};r=[];s=[];v=[]
    for j,z in enumerate(vectors(c,E,d,group)):
        for k,a in z.items():
            r.append(j);s.append(ids.setdefault(k,len(ids)));v.append(a)
    F=coo_matrix((v,(r,s)),shape=(len(E),len(ids))).tocsr()
    # Deduplicate weakly constrained rows indirectly via HiGHS presolve.
    def lp(*a,**kw):
        import warnings
        with warnings.catch_warnings():
            warnings.filterwarnings('ignore',message='Unrecognized options detected')
            return linprog(*a,method='highs-ds',options={'threads':1},**kw)
    sol=lp(np.zeros(F.shape[1]),A_ub=-F,b_ub=-np.ones(len(E)),bounds=(None,None))
    if sol.success:
        for f in [1,2,3,4,6,8,12,16,32,64,256,1024,2**20]:
            k=np.rint(sol.x*f).astype(np.int64)
            if np.min(F@k)>0:
                return [1,[list(a)+[int(k[j])] for a,j in ids.items() if k[j]]]
        raise ValueError('no rounded certificate')
    assert sol.status==2,sol.message
    ans=lp(np.zeros(len(E)),A_eq=vstack([F.T,coo_matrix(np.ones((1,len(E))))]),b_eq=np.r_[np.zeros(F.shape[1]),1])
    assert ans.success
    for p in (128,4096,10**6,10**8):
        y=[(j,Q(float(u)).limit_denominator(p)) for j,u in enumerate(ans.x) if u>1e-10]
        m=math.lcm(*(u.denominator for j,u in y))
        cert=[0,[[j,int(u*m)] for j,u in y if u]]
        try:verify(c,E,d,group,cert);return cert
        except AssertionError:pass
    # Rational reconstruction from the support of an extreme ray. A large
    # determinant can make entrywise rational approximation unreliable.
    ix=[j for j,t in enumerate(ans.x) if t>0]
    n=len(ix)
    A=[[Q(int(u)) for u in row]+[Q(0)] for row in F[ix].toarray().T]
    A.append([Q(1)]*(n+1))
    for j in range(n):
        k=next(i for i in range(j,len(A)) if A[i][j])
        A[k],A[j]=A[j],A[k]
        v=A[j][j];A[j]=[t/v for t in A[j]]
        for k,r in enumerate(A):
            if k!=j and r[j]:A[k]=[u-r[j]*b for u,b in zip(r,A[j])]
    x=[r[-1] for r in A[:n]]
    m=math.lcm(*(u.denominator for u in x))
    cert=[0,[[j,int(u*m)] for j,u in zip(ix,x) if u]]
    verify(c,E,d,group,cert)
    return cert
