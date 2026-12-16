"""C200. Rational finite checks of the maximal-degree logistic examples and midpoint obstruction."""
from pathlib import Path
from fractions import Fraction as Q
import csv,math,sys,itertools,io

def example(p):
    # All affine readings measured in log units. Logistic values are rational.
    m=p-1;a=4*m
    lower=Q(1,33)
    upper=((1+Q(1,a*a))**m-1)/8
    assert 0<upper<lower
    V=itertools.product([-1,1],repeat=m)
    left=right=Q(0);dist=Q(1);total=0
    for v in V:
        k=v.count(-1);z=a**(2*k)
        lo=Q(1,1+32*z);hi=Q(1,1+8*z)
        assert lo<hi
        if math.prod(v)>0:left+=lo;right+=hi
        else:left-=hi;right-=lo
        dist=min(dist,(hi-lo)/2);total+=1
    assert 0<lower-upper<=left<right and total==2**m
    if p<=7:
        # Verify the explicit full score including the mixed y0 * threshold(v) offset.
        Y=list(itertools.product([-1,1],repeat=p))
        def interval(v):
            z=a**(2*v.count(-1))
            return Q(1,1+32*z),Q(1,1+8*z)
        t=[sum(interval(y[1:]))/2 for y in Y]
        for i,y in enumerate(Y):
            w=interval(y[1:])[int(y[0]>0)]
            other=[Q(2,3) if v==1 else Q(1,3) for v in y[1:]]
            def score(j):
                z=Y[j]
                return (w-t[j])*z[0]+12*sum((x-Q(1,2))*k for x,k in zip(other,z[1:]))
            assert score(i)>max(score(j) for j in range(len(Y)) if j!=i)
    return dict(p=p,histories=2**p,before=1,after=p,lower_Q=str(left),upper_Q=str(right),
                smallest_halfwidth=float(dist),explicit_test=int(p<=7))
def main():
    rows=[example(p) for p in range(3,14)]
    f=Path(__file__).with_name('universel.csv')
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
    b=s.getvalue().encode()
    if '--check' in sys.argv:assert b==f.read_bytes()
    else:f.write_bytes(b)
    print('Exact logistic examples',len(rows))
if __name__=='__main__':main()
