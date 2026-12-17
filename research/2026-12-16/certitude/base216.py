"""C216. Rows are aligned by reproducing the C215 shuffles, never sorted by an observed guess."""
import sys,math,itertools,csv,io,os
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
D=Path(__file__).resolve().parent
S=D.parent/'structure'
sys.path.insert(0,str(S))
sys.path.insert(0,str(D))
os.environ['OPENBLAS_NUM_THREADS']='1'
def read(name,root=D):
    return list(csv.DictReader(io.StringIO((root/(name+'.csv')).read_text('utf8'))))
def save(name,s):
    data=s.encode()
    if '--check' in sys.argv:assert (D/name).read_bytes()==data,name
    else:(D/name).write_bytes(data)
def emit(name,H):
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=H[0].keys(),lineterminator='\n')
    w.writeheader();w.writerows(H);save(name+'.csv',s.getvalue())
def group(H,*cols):
    W=defaultdict(list)
    for r in H:W[tuple(r[c] for c in cols)].append(r)
    return W
def dot(x,y):
    assert len(x)==len(y)
    return sum(a*b for a,b in zip(x,y))
def rnd(x):return round(float(x),9)
scale=1<<40
unit=10**11
def parse(x):return tuple(map(int,x.split()))
def string(X):return ' '.join(map(str,X))
def cube(x):return tuple(2*int(v)-1 for v in x)
def ham(x,y):return sum(u!=v for u,v in zip(x,y))
def pairs(n):return itertools.combinations(range(n),2)
def tables():
    for k,H in group(read('table'),'model','face').items():
        X=[parse(r['raw']) for r in H]
        Z=[cube(r['code']) for r in H]
        truth=[int(r['truth']) for r in H]
        assert len(H)==len(set(Z))==len(set(truth))==64 and all(len(x)==16 for x in X)
        yield tuple(map(int,k)),X,Z,truth
