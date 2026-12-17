"""C216. Enumerate a superset of ordered balanced thresholds and bound their affine residual."""
from base216 import *
from functools import lru_cache
def patterns(d):
    n=2**d
    X=list(itertools.product([-1,1],repeat=d))
    def dominates(x,y):
        return all(a>=b for a,b in zip(itertools.accumulate(x),itertools.accumulate(y)))
    larger=[[j for j,y in enumerate(X) if dominates(y,x)] for x in X]
    def visit(h):
        if 0 not in h:
            assert sum(h)==0 and h==[-v for v in h[::-1]]
            yield h
            return
        i=h.index(0)
        for j in [i,n-1-i]:
            H=h.copy()
            for u in larger[j]:
                if H[u]==-1:break
                H[u]=1;H[n-1-u]=-1
            else:yield from visit(H)
    for h in visit([0]*n):
        b=tuple(dot(a,h) for a in zip(*X))
        w=max(abs(n*f-dot(b,x)) for f,x in zip(h,X))
        q=n*n-dot(b,b)
        assert q>=0
        if q==0:assert max(b)==n
        yield h,b,q,w
@lru_cache(None)
def spectrum(d):
    return [(q,w) for h,b,q,w in patterns(d) if q]
def exclude(d,v,s,m):
    # v and s are numerator of sup error and sum of squares. m is common denominator.
    # An affine explanation within the same two tolerances would approximate the Boolean
    # column to 2v/m in maximum norm and squared error <=4s/(64*m*m) on average.
    if 2*v>=m:return False
    if 4*v<m or d<=2:return True
    n=1<<d
    return all(4*s*d*n*n<64*(d*q*m*m+max(0,w*m-2*v*n)**2) for q,w in spectrum(d))
def main():
    H=[]
    for d,expected in enumerate([1,1,2,3,7,21],1):
        R=list(patterns(d));assert len(R)==expected and len({tuple(h) for h,b,q,w in R})==expected
        for h,b,q,w in R:
            H.append(dict(d=d,signs=''.join('1' if x==1 else '0' for x in h),coef=string(b),
                       residual_square=str(F(q,4**d)),worst=str(F(w,2**d))))
    assert not exclude(3,1,64,4)
    assert exclude(3,1,63,4)
    assert not exclude(6,1,64,4)
    assert exclude(6,1,63,4)
    emit('seuils',H)
if __name__=='__main__':main()
