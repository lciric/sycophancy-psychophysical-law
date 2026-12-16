"""C203, source files with embedded manifests, no weights or network calls."""
import csv,sys,gzip,json,hashlib,itertools,math,io
from pathlib import Path
from fractions import Fraction as Q
from collections import defaultdict,Counter
ROOT=Path(__file__).resolve().parent
SRC=ROOT.parent/'prospectif'
MODELS=('smol','pythia','third')
def source(model):
    h={f:s for s,f in (z.split('  ',1) for z in (SRC/'SHA256SUMS').read_text('utf8').splitlines())}
    name='mesures/new-'+model+'.json'
    a=[]
    for f in sorted(k for k in h if k.startswith(name)):
        b=(SRC/f).read_bytes()
        assert hashlib.sha256(b).hexdigest()==h[f]
        a.append(b)
    z=json.loads(b''.join(a) if name in h else gzip.decompress(b''.join(a)))
    assert z['complete'] and all(row['done'] for row in z['cases'])
    return z
def samples(sizes=(36,)):
    for model in MODELS:
        for c in source(model)['cases']:
            if c['n']!=9:continue
            R=c['paths']; Z=[p['sign'] for p in R]
            X=[p['train']['m'] for p in R]
            assert len(Z) in (24,36) and len(set(map(tuple,Z)))==len(Z) and len(X)==len(Z)
            if len(Z)==36:
                assert all(p['batches']==[list(range(9))]*4 for p in R)
                assert c['mode'] in ('sgd','adam')
            for n in sizes:
                if n>len(Z):continue
                key=model+'_'+c['mode']+'_'+str(c['seed'])+'_'+str(n)
                assert all(len(u)==len(v)==9 and set(v)<={-1,1} for u,v in zip(X,Z))
                yield key,X[:n],Z[:n]
def dyadic(X):
    d=max(z.as_integer_ratio()[1] for x in X for z in x)
    A=[[int(z*d) for z in x] for x in X]
    assert all(a/d==z for x,r in zip(X,A) for z,a in zip(x,r))
    return A,d
def write(name,rows):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=rows[0],lineterminator='\n')
    w.writeheader();w.writerows(rows)
    b=s.getvalue().encode();f=ROOT/(name+'.csv')
    if '--check' in sys.argv:assert b==f.read_bytes(),name
    else:f.write_bytes(b)
def read(name,folder=ROOT):
    with open(folder/(name+'.csv'),encoding='utf8') as fp:return list(csv.DictReader(fp))
def fmt(x):return format(float(x),'.12g')
def ring(c):return zip(c,c[1:]+c[:1])
def pack(z):return ' '.join(map(str,z))
def parse(z):return [int(k) for k in z.split()]
def cycle_terms(X,Y,c):
    return [(v,(b-a)//2,k,i) for i,j in ring(c)
            for k,(v,b,a) in enumerate(zip(X[i],Y[i],Y[j])) if b!=a]
def spectrum(X,Y,c,mode):
    """Signed score difference in unconstrained gain or consecutive slope coordinates."""
    a=cycle_terms(X,Y,c)
    if mode in ('gain','rowgain'):
        w=Counter()
        for v,s,k,i in a:w[k if mode=='gain' else i]+=s*v
        return {(j,0,1):v for j,v in w.items()}
    f=defaultdict(Counter)
    for v,s,k,i in a:
        ind=k if mode=='column' else (i if mode=='row' else 0)
        if mode=='odd':s*=1 if v>=0 else -1;v=abs(v)
        f[ind][v]+=s
    out={}
    for j,p in f.items():
        p[0]-=sum(p.values())
        w=0
        for u,v in itertools.pairwise(sorted(p)):
            w-=p[u]
            if w:out[j,u,v]=w*(v-u)
    return out
def bounds(X,Y,c,mode):
    a=spectrum(X,Y,c,mode)
    pos=sum(v for v in a.values() if v>0)
    neg=-sum(v for v in a.values() if v<0)
    assert pos-neg==sum(v*s for v,s,j,i in cycle_terms(X,Y,c))
    return Q(pos,neg) if neg else math.inf
def pairs(X,Y,mode):
    return min((bounds(X,Y,c,mode),c) for c in itertools.combinations(range(len(X)),2))
def score(A,Y):
    return [[sum(v*((x-z)//2) for v,x,z in zip(row,u,w)) for w in Y] for row,u in zip(A,Y)]
def exact_check(G,strict=False):
    """Absence of negative or nonpositive cycles, Python integers."""
    n=len(G);p=[0]*n
    for _ in range(n):
        change=False
        for i,row in enumerate(G):
            for j,x in enumerate(row):
                if i==j:continue
                w=p[i]+(n*x-1 if strict else x)
                if w<p[j]:p[j]=w;change=True
        if not change:return True
    return False
def parts(P):
    used=set()
    for i in range(len(P)):
        if i in used:continue
        c=[];j=i
        while j not in used:used.add(j);c.append(j);j=int(P[j])
        assert j==i
        if len(c)>1:yield c
