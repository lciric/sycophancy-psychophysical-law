"""C199. Finite checks of a family separating strict affine bit readout from additive assignment scores."""
from pathlib import Path
import csv,sys,itertools,io
from math import gcd
from fractions import Fraction as F
ROOT=Path(__file__).parent

def matmul(z,r):return sum(u*v for u,v in zip(z,r,strict=True))
def construction(p):
    Y=list(itertools.product((-1,1),repeat=p))
    w=[(1<<p)+(1<<j) for j in range(p)]
    h=[matmul(w,y) for y in Y]
    assert len(set(h))==len(Y) and 2*max(w)<sum(w)
    X=[[v]+[y[0]*b for b in y[1:]] for y,v in zip(Y,h)]
    assert all(X[i][0]==-X[-i-1][0] and X[i][1:]==X[-i-1][1:] for i in range(len(X)))
    minimum=min(b-a for a,b in itertools.pairwise(sorted(h)))
    assert minimum>=2
    for j in range(p):
        z=[v*y[j] for v,y in zip(h,Y)]
        a=sum(u for u in z if u>0);b=-sum(u for u in z if u<0)
        weights=[b if u>0 else a for u in z]
        assert min(weights)>0
        for col in zip(*[[1]+x for x in X]):
            assert sum(t*y[j]*v for t,y,v in zip(weights,Y,col))==0
    # Multiply the scores and potentials in the proof by 2p.
    lower=p*minimum**2-2*(p-1)
    actual=None
    if p<=8:
        actual=min(p*(h[i]-h[j])**2+matmul(X[i][1:],[u-v for u,v in zip(y[1:],z[1:])])
                   for i,y in enumerate(Y) for j,z in enumerate(Y) if i!=j)
        assert actual>=lower>0
    return dict(p=p,points=len(Y),first_weights=' '.join(map(str,w)),blocked_bits=p,separation=minimum,
                scaled_lower=lower,scaled_minimum=actual,score_determinant=2*p*w[0])
def main():
    # A two-bit score with no ties strictly orders the larger coefficient's bit.
    for a,b in itertools.product(range(-15,16),repeat=2):
        pts=sorted((a*s+b*t,s,t) for s,t in itertools.product((-1,1),repeat=2))
        if len(set(z[0] for z in pts))==4:
            assert any(r[0]==r[1]!=r[2]==r[3] for r in list(zip(*pts))[1:])
    rows=[construction(p) for p in range(3,13)]
    out=io.StringIO();w=csv.DictWriter(out,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
    b=out.getvalue().encode();path=ROOT/'separation.csv'
    if '--check' in sys.argv:assert path.read_bytes()==b
    else:path.write_bytes(b)
    print('All checks passed for',len(rows),'dimensions')
if __name__=='__main__':main()
