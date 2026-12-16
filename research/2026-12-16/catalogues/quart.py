"""C198. Finite upper and lower bounds on exact generic recovery, with unknown true binary catalogue."""
from math import comb,log2,ceil
from itertools import combinations
from pathlib import Path
import tempfile,sys,csv
from rigidite import write,ROOT

def attack(C,p):
    # Swap the first two bits, complement both if this fixes more rows.
    C=set(C)
    n=len(C)
    assert p>=2 and n>=2
    unequal=sum((x&3) in (1,2) for x in C)
    flip=int(2*unequal>n)
    def f(x):return x^(3 if ((((x>>1)^x)&1)^flip) else 0)
    fixed=sorted(x for x in C if x==f(x))
    if len(fixed)==n:return None # rank-deficient source with redundant columns
    single=sorted(x for x in C if f(x) not in C)
    h=len(single)
    assert len(fixed)*2>=n and h<=n//2
    R=C.copy()
    for a,b in zip(single[::2],single[1::2]):
        R.remove(b);R.add(f(a))
    if h%2:
        R.remove(fixed[0]);R.add(f(single[-1]))
    assert len(R)==n and len(R-C)==(h+1)//2<=(n+2)//4
    assert {f(x) for x in R}==R and any(f(x)!=x for x in R)
    return R,flip,h
def finite(p,n,h,t):
    # h = upper threshold for a heavy proper affine subspace.
    assert n>p and h>p and h<n and 2*h>n+p and n-2*t>=h
    k=(n-2*t-h+3)//3 # ceil((n-2t-h+1)/3)
    assert 3*(k-1)<n-2*t-h+1<=3*k
    N=1<<p;a=h-p;b=n-h
    # Expected count bounds. The optimized Chernoff/Markov ratio is rational.
    c=(comb(n,2),N)
    u=(comb(n,p)*(a+b)**(a+b),2**(a+b)*a**a*b**b)
    m=(n**(2*k),2**(p*max(0,k-p-1)))
    # Exact check that each contribution is < 1/3; logarithms for display only.
    valid=all(3*x<y for x,y in (c,u,m))
    def display(z):return round(log2(z[0])-log2(z[1]),4)
    return dict(p=p,n=n,h=h,t=t,k=k,fraction=t/n,attack_ceiling=(n+2)//4,
                log2_collisions=display(c),log2_heavy=display(u),log2_matching=display(m),
                certified=int(valid))
def all_tests(out):
    toy=[]
    for p in (2,3,4):
        for n in range(p+1,2**p+1):
            count=skip=great=0
            for K in combinations(range(2**p),n):
                res=attack(K,p)
                if res is None:skip+=1;continue
                R,f,h=res
                great=max(great,len(R-set(K)))
                count+=1
            if count:toy.append(dict(p=p,n=n,tested=count,hyperplane_skipped=skip,maximum_used=great,
                                     attack_ceiling=(n+2)//4))
    write(toy,out/'attaque.csv')
    rows=[]
    for p,n,e in [(7,24,8),(7,36,8),(32,2048,5),(48,8192,6),(64,16384,8),(64,65536,16),
                  (80,131072,20),(96,262144,24)]:
        t=n//4-(n+e-1)//e;h=max(n//2+(n+e-1)//e,(n+p)//2+1)
        x=finite(p,n,h,t)
        rows.append(x);print(x,flush=True)
    assert rows[-1]['certified'] and not rows[0]['certified']
    write(rows,out/'borne.csv')
if __name__=='__main__':
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            all_tests(Path(td))
            for f in ('attaque.csv','borne.csv'):assert (Path(td)/f).read_bytes()==(ROOT/f).read_bytes()
    else:all_tests(ROOT)
