"""C198. Re-evaluate the exact C196 pivot schedule on 16 external anonymous margins."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'anonyme'))
from pivots import *

def verified():
    H={k:v for v,k in [line.split('  ',1) for line in (HERE/'SHA256SUMS').read_text('utf8').splitlines()]}
    for f in ('opaque.py','controle.py','pivots.py','pivots.csv','controle.csv'):
        assert hashlib.sha256((HERE/f).read_bytes()).hexdigest()==H[f]

def grids():
    rng=np.random.default_rng(19642)
    prior=list(csv.DictReader((HERE/'controle.csv').open(encoding='utf8')))
    for row,(model,mode,seed,n,k,chosen,key,X,Y) in zip(prior,data(),strict=True):
        a=rng.permutation(n);b=rng.permutation(n)
        U=X[a][:,rng.permutation(X.shape[1])]*rng.choice([-1,1],X.shape[1])
        Z=Y[b];C=np.column_stack([rng.permutation(x) for x in U.T])
        if key!='external16':continue
        assert X.shape==(n,16) and Y.shape==(n,7)
        yield dict(model=model,mode=mode,n=n,subset=k,selected=chosen),U,Z,C,np.argsort(b)[a],int(row['hits'])

def alter(Z,n,k):
    pool=[(i,j) for i in range(len(Z)) for j in allowed(Z,i)]
    rng=np.random.default_rng([198,n,k])
    # Choose uniformly from absent neighbours in lexicographic catalogue order.
    pool.sort(key=lambda t:(tuple(Z[t[0]]),t[1]))
    i,j=pool[rng.integers(len(pool))]
    F=Z.copy();F[i,j]*=-1
    assert len(set(map(tuple,F)))==len(F) and np.sum(Z!=F)==1
    return F,i,j

def allowed(Z,i):
    for j in range(Z.shape[1]):
        z=Z[i].copy();z[j]*=-1
        if not np.any(np.all(Z==z,axis=1)):yield j

def fit(U,Z):
    v=estimate(U,Z)[0]['profile_swap']
    A=rounded(U,7);B=rounded(Z,7)
    return v,solve(A,B,v)

def check(A,Z):
    # A and B include the common intercept. PRESS residuals are rotation-invariant.
    B,r,_=project(Z,7)
    assert r==7
    D=np.eye(len(Z))-B
    assert np.min(D.diagonal())>1e-8
    R=np.maximum(0,(D@A@D).diagonal()/D.diagonal()**2)
    d=np.linalg.norm(A-B)/np.sqrt(14)
    return d,R
def audit(U,F,t):
    A,r,_=project(U,7)
    assert r==7
    Z=F[t].copy()
    d,R=check(A,Z)
    i=int(R.argmax());ratio=R[i]/max(1e-15,np.median(R))
    best=d;jbest=-1
    for j in allowed(Z,i):
        G=Z.copy();G[i,j]*=-1
        q,_=check(A,G)
        if q<best-1e-12:best=q;jbest=j
    if jbest>=0:Z[i,jbest]*=-1
    return dict(distance=d,ratio=ratio,accept=int(d<=.4 and ratio<=4),suspect=int(t[i]),
                bit=jbest,after=best),Z

def cases():
    verified()
    old={(r['model'],r['mode'],int(r['n'])):r for r in csv.DictReader((HERE/'pivots.csv').open(encoding='utf8')) if r['source']=='external16'}
    for key,U,Z,C,truth,h0 in grids():
        F,i,j=alter(Z,key['n'],key['subset'])
        for label,X,Y in [('intact',U,Z),('scrambled',C,Z),('bit',U,F)]:
            v,t=fit(X,Y)
            info,repaired=audit(X,Y,t)
            # Ground truth enters scoring only.
            expected=Z[truth]
            def hits(H):return int(np.all(H==expected,axis=1).sum())
            if label=='intact':
                assert hits(Y[v])==h0
            if key['selected'] and label!='bit':
                r=old[key['model'],key['mode'],key['n']]
                assert hits(Y[t])==int(r[('null_' if label=='scrambled' else '')+'hits'])
            yield dict(**key,kind=label,starts=3*len(Y)+1,profile=hits(Y[v]),hits=hits(Y[t]),
                  correct_indices=int(sum(t==truth)),**info,repair_hits=hits(repaired),altered_row=i if label=='bit' else -1,
                  altered_bit=j if label=='bit' else -1,located=int(label=='bit' and i==info['suspect']),
                  corrected_bit=int(label=='bit' and i==info['suspect'] and j==info['bit']))

def run(out):
    controls()
    rows=[]
    for z in cases():
        rows.append(z)
        if len(rows)%24==0:print('completed',len(rows),flush=True)
    assert len(rows)==576
    write('essai',rows,out)

def replay(target,names):
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            target(Path(td))
            for f in names:
                path=f+'.csv'
                assert (Path(td)/path).read_bytes()==(ROOT/path).read_bytes(),path
    else:target(ROOT)
if __name__=='__main__':replay(run,['essai'])
