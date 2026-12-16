"""C201. Universal shared affine rules on relative queries. Exact integer certificates."""
from mesures import *
def dataset():
    H=[]
    for m,l in itertools.product(MODELS,LANG):
        H+=bank(m,l)
    return [t[0] for t in H]
def prepare(H):
    scale=max(Q(x).denominator for row in H for x in row)
    rows=[]
    for j,M in enumerate(H):
        X=[int(Q(x)*scale) for x in M]
        assert all(Q(v,scale)==x for v,x in zip(X,M))
        for k in range(8):
            rows.append([parity(k)*X[k^j] for j in range(8)]+[parity(k)*scale])
    return rows,scale
def ints(v):return ' '.join(map(str,v))
def normalize(x):
    d=math.lcm(*(v.denominator for v in x))
    a=[int(t*d) for t in x];g=math.gcd(*a)
    return [t//g for t in a]
def kernel(rows):
    # Unique dependence up to normalization.
    A=[list(map(Q,col)) for col in zip(*rows,strict=True)]
    m=0;p=[];n=len(rows)
    for j in range(n):
        k=next((k for k in range(m,len(A)) if A[k][j]),None)
        if k is None:continue
        A[k],A[m]=A[m],A[k];pivot=A[m][j]
        A[m]=[x/pivot for x in A[m]]
        for k in range(len(A)):
            if k!=m and A[k][j]:
                A[k]=[u-A[k][j]*b for u,b in zip(A[k],A[m])]
        m+=1;p.append(j)
    if n-m!=1:return None
    j=next(k for k in range(n) if k not in p)
    z=[Q(0)]*n;z[j]=Q(1)
    for k,i in enumerate(p):z[i]=-A[k][j]
    return normalize(z)
def dot(a,b):return sum(u*v for u,v in zip(a,b,strict=True))
def check(M,g,row):
    q=list(g)+[8]
    w=list(map(int,row['w'].split()))
    if int(row['strict']):
        v=min(sum(x[k]*t for k,t in zip(q,w,strict=True)) for x in M)
        assert v==int(row['gap']) and v>0
    else:
        ii=list(map(int,row['ids'].split()))
        assert len(w)==len(ii) and min(w)>0 and all(0<=i<len(M) for i in ii)
        assert all(dot(w,[M[i][k] for i in ii])==0 for k in q)
def solve(M,s,g):
    import numpy as np
    from scipy.optimize import linprog
    q=list(g)+[8]
    A=np.array(M,dtype=float)[:,q]/s
    R=linprog(np.zeros(len(q)),A_ub=-A,b_ub=-np.ones(len(A)),bounds=(None,None),method='highs')
    if R.success:
        for unit in (10**5,10**9,10**13,10**16):
            w=[round(float(t)*unit) for t in R.x]
            gap=min(sum(x[k]*t for k,t in zip(q,w)) for x in M)
            if gap>0:return dict(strict=1,ids='',w=ints(w),gap=gap)
    rng=np.random.default_rng(201)
    for _ in range(12):
        b=linprog(rng.random(len(A)),A_eq=np.vstack((A.T,np.ones(len(A)))),b_eq=np.r_[np.zeros(len(q)),1],method='highs')
        if not b.success:continue
        for tol in (1.e-10,0.,1.e-7):
            ii=list(map(int,np.flatnonzero(b.x>tol)))
            if not ii:continue
            u=kernel([[M[i][k] for k in q] for i in ii])
            if u and min(u)>0:return dict(strict=0,ids=ints(ii),w=ints(u),gap=0)
    raise RuntimeError(('uncertified',g))
def supports():
    for k in range(1,5):yield from itertools.combinations(range(8),k)
def main():
    H=dataset();M,s=prepare(H);assert len(M)==1920
    if '--check' in sys.argv:
        rows=read('affines')
        for g,z in zip(supports(),rows,strict=True):
            assert ints(g)==z['queries'] and s==int(z['scale'])
            check(M,g,z)
    else:
        rows=[]
        for g in supports():
            z=solve(M,s,g);check(M,g,z)
            rows.append(dict(n=len(g),queries=ints(g),scale=s,**z))
        write('affines',rows)
    for n in range(1,5):
        C=[z for z in rows if int(z['n'])==n]
        print(n,len(C),sum(int(z['strict']) for z in C),flush=True)
if __name__=='__main__':main()
