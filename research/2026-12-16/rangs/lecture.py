"""C199. All labels opened. Exact witnesses for or against affine linear threshold readout."""
from moteur import *
from scipy.optimize import linprog
from math import gcd,lcm
from fractions import Fraction

def dyadic(M):
    rows=[[1.]+list(z) for z in M]
    d=max(float(v).as_integer_ratio()[1] for z in rows for v in z)
    F=[]
    for z in rows:
        rec=[]
        for v in z:
            p,q=float(v).as_integer_ratio()
            assert d%q==0
            rec.append(p*(d//q))
        F.append(rec)
    return F
def canonical(v):
    d=lcm(*(x.denominator for x in v))
    z=[int(x*d) for x in v]
    t=gcd(*z)
    assert t>0
    return [x//t for x in z]

def kernel(A):
    # Exact signed minors recovered by rational elimination on the support of a basic LP solution.
    M=[[Fraction(int(x)) for x in r] for r in A]
    B=[];n=len(M[0])
    for j in range(n):
        pos=next((k for k in range(len(B),len(M)) if M[k][j]),None)
        if pos is None:continue
        i=len(B)
        M[i],M[pos]=M[pos],M[i]
        a=M[i][j]
        M[i]=[x/a for x in M[i]]
        for k,r in enumerate(M):
            if k!=i and r[j]:M[k]=[x-r[j]*b for x,b in zip(r,M[i])]
        B.append(j)
    C=[j for j in range(n) if j not in B]
    if len(C)!=1:return None
    v=[Fraction(0)]*n;v[C[0]]=Fraction(1)
    for k,j in enumerate(B):v[j]=-M[k][C[0]]
    return canonical(v)
def dot(a,b):return sum(u*v for u,v in zip(a,b,strict=True))
def solve_sign(M,y):
    # Conditioning is used to find short candidate witnesses, never for the final verdict.
    X=np.column_stack([np.ones(len(M)),M])
    Q,R=np.linalg.qr(X)
    assert np.linalg.matrix_rank(X)==X.shape[1]
    F=dyadic(M)
    Z=Q*y[:,None]
    S=[[int(v)*q for q in r] for v,r in zip(y,F)]
    d=Z.shape[1]
    fit=linprog(np.zeros(d),A_ub=-Z,b_ub=-np.ones(len(y)),bounds=[(None,None)]*d,method='highs')
    if fit.success:
        a=np.linalg.solve(R,fit.x)
        for t in (10**5,10**9,10**13):
            w=[round(float(v)*t) for v in a]
            low=min(dot(r,w) for r in S)
            if low>0:return 'separator',w,[]
    N=np.vstack([Z.T,np.ones(len(y))])
    rng=np.random.default_rng(1998)
    for _ in range(10):
        alt=linprog(rng.uniform(size=len(y)),A_eq=N,b_eq=np.r_[np.zeros(d),1],bounds=(0,None),method='highs')
        if not alt.success:continue
        for threshold in (1.e-10,0,1.e-7):
            ix=np.flatnonzero(alt.x>threshold)
            if not len(ix) or len(ix)>d+1:continue
            columns=list(zip(*(S[i] for i in ix)))
            w=kernel(columns)
            if w is not None and min(w)>0 and all(dot(r,w)==0 for r in columns):
                return 'collision',w,list(ix)
    return 'open',[],[]

def toy():
    A=np.array([[-1,-1],[1,-1],[-1,1],[1,1]],dtype=float)
    assert solve_sign(A,A[:,0]*A[:,1])[0]=='collision'
    assert solve_sign(A,A[:,0])[0]=='separator'

def grids_read():
    for m in ['smol','pythia']:
        for c in read(m)['cases']:
            if c['n']!=7:continue
            Y=np.array([p['sign'] for p in c['paths']])
            X=np.array([p['test']['m'] for p in c['paths']])
            assert X.shape==(128,16) and np.array_equal(Y,cube(7))
            yield dict(model=m,mode=c['mode']),X,Y

def main(out):
    toy()
    R=[];W=[]
    for key,X,Y in grids_read():
        for j in range(8):
            idx=np.arange(len(X)) if j<7 else np.flatnonzero(Y[:,0]!=Y[:,3])
            T=Y[idx,j if j<7 else 0]
            for label,y in [('true',T),('shuffle',np.random.default_rng([1999,j]).permutation(T))]:
                state,w,subset=solve_sign(X[idx],y)
                G=np.column_stack([np.ones(len(idx)),X[idx]])
                ls=G@np.linalg.lstsq(G,y,rcond=None)[0]
                rec=dict(**key,bit=str(j) if j<7 else '0_vs_3',labels=label)
                R.append(dict(**rec,n=len(y),least_squares_errors=int(sum(y*ls<=0)),
                     status=state,size=len(w),support=' '.join(map(str,idx[subset])),integers=' '.join(map(str,w))))
                if state=='collision':
                    W.append(dict(**rec,positive=sum(int(y[i])>0 for i in subset),
                               negative=sum(int(y[i])<0 for i in subset),mass=sum(x for x,i in zip(w,subset) if y[i]>0)))
                if label=='true':print(*key.values(),j,state,len(w),flush=True)
    write('lecture',R,out);write('collisions',W,out)
if __name__=='__main__':replay199(main,['lecture','collisions'])
