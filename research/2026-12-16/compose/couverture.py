"""C213. Lower bound by covering every small switch set with strict separating projections."""
from inverse213 import *
from fractions import Fraction
def objectives(Z,b,rng,needed=()):
    # Maximize the weakest margin on the baseline and requested alternatives.
    X=np.vstack([Z[:,b]]+[Z[i,k][None] for i,k in needed])
    c=rng.normal(size=16)
    P=linprog(c,A_ub=-X,b_ub=-np.ones(len(X)),bounds=(-150,150),method='highs-ds')
    if not P.success:
        P=linprog(np.zeros(16),A_ub=-X,b_ub=-np.ones(len(X)),bounds=(None,None),method='highs-ds')
    if P.success:return P.x
def masks(A,b,W):
    U=np.array(W,dtype=object)
    z=A.astype(object).reshape(-1,16)@U.T
    valid=[sum(1<<j for j,t in enumerate(row) if t>0) for row in z]
    assert all(valid[i*4+b]==2**len(W)-1 for i in range(32))
    return valid
def missing(M,b,n,d,limit=500):
    miss=[]
    def visit(i,h,L,V):
        if not V:
            miss.append(L);return
        if not h:return
        for j in range(i,32):
            for k in (1,2,3):
                if k==3 and h<2:continue
                visit(j+1,h-1-int(k==3),L+[(j,b^k)],V&M[j*4+(b^k)])
                if len(miss)>=limit:return
    visit(0,d,[],(1<<n)-1)
    return miss
def construct(b,depth=4):
    H=directions();_,l,v=np.linalg.svd(H.astype(float).reshape(-1,16),full_matrices=False)
    A=v.T/l
    X=H@A;W=[]
    rng=np.random.default_rng(7213+b)
    # Template directions are witnesses. Only their integer sign patterns matter.
    def add(needed=()):
        z=objectives(X,b,rng,needed)
        if z is None:return False
        p=A@z;p/=max(abs(p))
        w=[int(round(x*2**50)) for x in p]
        W.append(w);return True
    for _ in range(120):assert add()
    M=masks(H,b,W);level=0
    for d in range(1,depth+1):
        for it in range(32):
            D=missing(M,b,len(W),d,2500)
            if not D:break
            a=len(W)
            for k in rng.permutation(len(D)):
                subset=D[k];u=(1<<len(W))-1
                for i,j in subset:u &=M[4*i+j]
                if not u:
                    if not add(subset):return W,level
                    q=masks(H,b,W[-1:])
                    M=[z+(v<<(len(W)-1)) for z,v in zip(M,q)]
                if len(W)>=a+80:break
            print('augment',b,d,it,len(D),len(W),flush=True)
            if len(W)>1450:return W[:a],level
        else:break
        print('certified',b,d,len(W),flush=True)
        level=d
    return W,level
def main():
    import sys
    d0=5 if '--five' in sys.argv else 4
    H=[]
    for b in (0,3):
        W,d=construct(b,d0)
        H.extend(dict(base=b,depth=d,i=i,w=' '.join(map(str,v))) for i,v in enumerate(W))
    emit('couverture5' if d0==5 else 'directions',H)
if __name__=='__main__':main()
