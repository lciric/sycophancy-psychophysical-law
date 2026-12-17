"""C212. Inputs unlinked across banks. Identifiers reserved for scoring."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'transport'))
from polar import *
sys.path.insert(0,str(ROOT))
def emit(name,R):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=R[0],lineterminator='\n')
    w.writeheader();w.writerows(R)
    save212(name+'.csv',s.getvalue())
def save212(name,t):
    b=t.encode();p=ROOT/name
    if '--check' in sys.argv:assert b==p.read_bytes(),name
    else:p.write_bytes(b)
def fetch(name):return list(csv.DictReader(io.StringIO((ROOT/(name+'.csv')).read_text('utf8'))))
def inputs(s,t,seed=211):
    X,x,Y,y=load_pair(s,t,seed)
    # Reconstruct the source labels and reorder the features, never the target.
    G=banks()[s]
    z=calibrate(np.array(G['B'])[x],G['bits'])
    assert np.array_equal(z,x)
    return X[np.argsort(z)],Y,y
def normscore(A,Y):
    V=cp(Y)
    _,l,f=np.linalg.svd(V,full_matrices=False)
    return V@A.T-((A@f.T)**2)@l/2
def assign212(M):
    return match(-M)
def nearest(P,Y):
    return assign212(-cdist(Y,P,'sqeuclidean'))
def least(B,W):
    return np.linalg.lstsq(B,W,rcond=1e-10)[0]
def design(X,t):
    if t=='raw':C=X
    elif t=='axes':C=Q
    elif t=='six':C=np.c_[Q[:,strong],Q[:,0]+Q[:,3]]
    elif t=='deg2':C=np.c_[Q,np.array([Q[:,i]*Q[:,j] for i,j in itertools.combinations(range(7),2)]).T]
    return np.c_[np.ones(128),C]
def update(H,p,Y):
    return H@least(H[p],Y)
def masks(y):
    for i in range(128):yield 'one',i,y!=i
    for i in weak:yield 'pair',int(i),~np.isin(y,[i,i^9])
    for n in (2,8,32,64):
        g=np.random.default_rng(4110+n)
        for i in range(32):yield 'n'+str(n),i,~np.isin(y,g.choice(I,n,replace=False))
def report(truth,p):
    d=np.bitwise_xor(truth,p)
    a=(d&118)!=0;b=(Q[truth,0]+Q[truth,3])!=(Q[p,0]+Q[p,3])
    return dict(n=len(p),errors=int((d!=0).sum()),strong=int(a.sum()),level=int(b.sum()),
        within=int(((d!=0)&~a&~b).sum()),bits=int((Q[truth]!=Q[p]).sum()),unique=len(set(p)),
        support=int(set(truth)==set(p)),exact=int((truth==p).all()))
def summary(R,cols):
    S=[]
    for keys,G in group(R,*cols).items():
        S.append(dict(zip(cols,keys),trials=len(G),**{k:sum(r[k] for r in G) for k in ('n','errors','strong','level','within','bits','support','exact')}))
    return S
def wrong():
    f=Q.astype(float)
    assert np.array_equal(nearest(f,f[::-1]),I[::-1])
    v=f.copy();v[:,3]=v[:,0]
    assert np.array_equal(v[I^8],v)
    H=design(f,'axes');Y=f*2+4
    keep=I!=2
    assert np.array_equal(nearest(update(H,I[keep],Y[keep]),Y[keep]),I[keep])
    # Zero in-sample error under relabeling. A fitted affine map alone is insufficient.
    assert np.allclose(update(H,I^1,Y)[I^1],Y)
