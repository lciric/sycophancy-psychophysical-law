"""C199. Finite checks of a family with no affine bits and maximal order of polynomial class offsets."""
import sys,itertools,io,csv
from math import prod
from fractions import Fraction
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from separation import matmul

def test(p):
    m=p-1
    Y=list(itertools.product((-1,1),repeat=p))
    w=[(1<<m)+(1<<j) for j in range(m)]
    h=[matmul(w,y[1:]) for y in Y]
    chi=[prod(y) for y in Y]
    X=[[y[0]-2*prod(y[1:]),s]+[y[1]*u for u in y[2:]] for y,s in zip(Y,h)]
    assert len(set(map(tuple,X)))==len(Y)
    # Strictly positive combination of all signed augmented rows.
    for j in range(p):
        if j==0:t=[3 if c==1 else 1 for c in chi]
        else:
            t=[0]*len(Y)
            for k in ([-1,1] if m%2 else [0]):
                ids=[i for i,y in enumerate(Y) if k==0 or prod(y[1:])*y[j]==k]
                z=[Y[i][j]*h[i] for i in ids]
                a=sum(v for v in z if v>0);b=-sum(v for v in z if v<0)
                assert a>0 and b>0
                for i,v in zip(ids,z):t[i]=b if v>0 else a
                mass=sum(t[i] for i in ids)
                for i in ids:t[i]=Fraction(t[i],mass)
        assert min(t)>0
        for col in zip(*[[1]+x for x in X]):
            assert sum(a*y[j]*v for a,y,v in zip(t,Y,col))==0
    # Positive dual for the impossibility of every offset of degree below p.
    # Flip only bit zero, accumulating weights 3 and 1 according to full parity.
    assert sum(3 if c==1 else 1 for c in chi)==2*len(Y)
    for col in zip(*[[1]+x for x in X]):
        assert sum((3 if c==1 else 1)*y[0]*v for c,y,v in zip(chi,Y,col))==0
    # Net outflow per vertex equals 2 chi. Walsh products below order p have zero sum against it.
    if p<=9:
        for k in range(p):
            for J in itertools.combinations(range(p),k):
                assert sum(c*prod(y[a] for a in J) for c,y in zip(chi,Y))==0
    actual=''
    if p<=8:
        actual=min((Y[i][0]-Y[j][0])*X[i][0]+2*(chi[i]-chi[j])+m*(h[i]-h[j])**2+
                sum(v*(a-b) for v,a,b in zip(X[i][2:],Y[i][2:],Y[j][2:]))
                for i in range(len(Y)) for j in range(len(Y)) if i!=j)
        assert actual==2
    return dict(p=p,histories=len(Y),affine_bits=0,degree=p,total_dual_mass=2*len(Y),gap=2,enumerated=actual)

def main():
    rows=[test(p) for p in range(5,13)]
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
    f=Path(__file__).resolve().with_name('maximal.csv');b=s.getvalue().encode()
    if '--check' in sys.argv:assert f.read_bytes()==b
    else:f.write_bytes(b)
    print('Checked the maximal degree construction for',len(rows),'dimensions')
if __name__=='__main__':main()
