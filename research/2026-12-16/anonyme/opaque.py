"""C196. Unlabelled linear mixtures of a known catalogue. Only C194 synthetic runs."""
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
import csv,gzip,hashlib,json,sys,tempfile
HERE=Path(__file__).resolve().parent
SRC=HERE.parent/'prospectif'
def read(model):
    name='mesures/new-'+model+'.json'
    manifest={k:v for v,k in [x.split('  ',1) for x in (SRC/'SHA256SUMS').read_text('utf8').splitlines()]}
    keys=sorted(k for k in manifest if k.startswith(name))
    assert keys
    parts=[]
    for k in keys:
        b=(SRC/k).read_bytes()
        assert hashlib.sha256(b).hexdigest()==manifest[k]
        parts.append(b)
    data=b''.join(parts)
    z=json.loads(data if name in keys else gzip.decompress(data))
    assert z['complete'] and all(row['done'] for row in z['cases'])
    return z
def write(name,rows,out):
    with (out/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        csvw=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        csvw.writeheader()
        for row in rows:
            csvw.writerow({k:f'{v:.10g}' if isinstance(v,(float,np.floating)) else v for k,v in row.items()})
def project(Y,p):
    A=Y-Y.mean(axis=0)
    U,s,V=np.linalg.svd(A,full_matrices=False)
    assert p<=len(s)
    r=min(p,int((s>s[0]*max(A.shape)*np.finfo(float).eps).sum()))
    P=U[:,:r]@U[:,:r].T+1/len(Y)
    return P,r,0. if s[0]==0 else s[p-1]/s[0]
def signatures(P):
    return np.column_stack((P.diagonal(),np.sort(P,axis=1)))
def distances(a,b):
    return np.sum((a[:,None]-b[None,:])**2,axis=2)
def separation(Y):
    F=signatures(project(Y,Y.shape[1])[0])
    D=distances(F,F)
    np.fill_diagonal(D,np.inf)
    return float(np.sqrt(D.min()))
def rigid(Y):
    # A nonzero rational difference is certified by reduction modulo this prime.
    mod=1000003
    X=np.column_stack((np.ones(len(Y),dtype=np.int64),Y.astype(np.int64)))
    d=X.shape[1]
    G=np.column_stack((X.T@X,np.eye(d,dtype=np.int64)))%mod
    for i in range(d):
        piv=np.flatnonzero(G[i:,i])
        if not len(piv):return 0,0
        j=i+piv[0]
        G[[i,j]]=G[[j,i]]
        G[i]=G[i]*pow(int(G[i,i]),-1,mod)%mod
        c=G[:,i].copy();c[i]=0;G=(G-c[:,None]*G[i])%mod
    H=X@G[:,d:]@X.T%mod
    assert np.array_equal(H,H.T) and np.array_equal((H@X-X)%mod,np.zeros_like(X))
    return int(len(set(H.diagonal()))==len(Y)),int(len(np.unique(signatures(H),axis=0))==len(Y))
def change(A):
    return A.diagonal()[:,None]+A.diagonal()[None,:]-2*A
def polish(A,B,idx):
    # Each step strictly improves the squared Frobenius objective.
    r=idx.copy();H=change(A);steps=0
    while True:
        T=B[r][:,r];C=A@T
        D=H*change(T)-2*(C.diagonal()[:,None]+C.diagonal()[None,:]-C-C.T)
        i,j=np.unravel_index(D.argmax(),D.shape)
        if D[i,j]<1e-12:return r,steps
        r[i],r[j]=r[j],r[i]
        assert abs(np.sum(A*(B[r][:,r]-T))-D[i,j])<1e-9
        steps+=1
        assert steps<500
def estimate(M,Y):
    p=Y.shape[1];A,ra,small=project(M,p);B,rb,_=project(Y,p)
    F=signatures(A);G=signatures(B)
    result={}
    for key,k in [('diag',1),('profile',F.shape[1])]:
        v=linear_sum_assignment(distances(F[:,:k],G[:,:k]))[1]
        z,nsteps=polish(A,B,v)
        result[key]=v;result[key+'_swap']=z
    return result,ra,rb,small
def probe(M,Y,rng):
    # Randomly signed and permuted axes. Each of the two row orderings is hidden.
    n,q=M.shape;a=rng.permutation(n);b=rng.permutation(n)
    X=M[a][:,rng.permutation(q)]*rng.choice([-1,1],q)
    Z=Y[b]
    assert len(set(map(tuple,Z)))==n
    guesses,rx,ry,small=estimate(X,Z)
    C=np.column_stack([rng.permutation(x) for x in X.T])
    leak,_,_,_=estimate(C,Z)
    scores={k:int(sum(b[v]==a)) for k,v in guesses.items()}
    for k,v in leak.items():scores['null_'+k]=int(sum(b[v]==a))
    # True matching used for diagnostics only, never by estimate().
    dist=np.linalg.norm(project(X[np.argsort(a)],Y.shape[1])[0]-project(Y,Y.shape[1])[0])
    return dict(rank_x=rx,rank_y=ry,relative_min=small,distance=dist,**scores)
def controls():
    # A star and a nontrivial permutation of its rows admit the same anonymous marginals.
    s=np.ones((8,7),dtype=int);s[1:]-=2*np.eye(7,dtype=int)
    t=s.copy();t[[0,5]]=t[[5,0]]
    L=np.linalg.solve(np.c_[np.ones(8),t],s)
    assert np.array_equal(L,np.rint(L)) and np.array_equal(np.c_[np.ones(8),t]@L,s)
    assert abs(np.linalg.det(L[1:]))>.9 and rigid(s)==(0,0)
    rng=np.random.default_rng(196)
    for i in range(12):
        Y=cube(7)[rng.permutation(128)[:36]]
        assert rigid(Y)[1]
        R=rng.normal(size=(7,16))
        z=probe(Y@R+rng.normal(size=16),Y,rng)
        assert z['profile']==36 and z['profile_swap']==36
    print('Star counterexample and 12 affine controls passed')
def cube(p):
    return 1-2*((np.arange(2**p)[:,None]>>np.arange(p))&1)
def plans(n):
    codes=cube(7);plans=[]
    for seed in range(19600,19632):
        ix=np.random.default_rng(seed).permutation(128)[:n]
        plans.append((separation(codes[ix]),seed,ix))
    j=max(range(len(plans)),key=lambda i:plans[i][0])
    return [(s,k,ix,int(i==j)) for i,(s,k,ix) in enumerate(plans)]
def data():
    rng=np.random.default_rng(19642)
    for model in ['smol','pythia','third']:
        f=read(model)
        for c in f['cases']:
            Y=np.array([p['sign'] for p in c['paths']])
            X=np.array([p['train']['m'] for p in c['paths']])
            if c['n']==9:
                for n in [24,36]:
                    if n>len(X):continue
                    yield model,c['mode'],c['seed'],n,0,0,'train9',X[:n],Y[:n]
            else:
                assert c['n']==7 and np.array_equal(Y,cube(7))
                assert not set(c['train']).intersection(c['test'])
                R=np.array([p['test']['m'] for p in c['paths']])
                for n in [24,36]:
                    for s,k,ix,chosen in plans(n):
                        for key,F in [('train7',X),('external7',R[:,:7]),('external16',R)]:
                            yield model,c['mode'],c['seed'],n,k,chosen,key,F[ix],Y[ix]
def main(out):
    controls()
    rows=[];rng=np.random.default_rng(19642)
    for model,mode,seed,n,k,chosen,key,X,Y in data():
        d,r=rigid(Y)
        rows.append(dict(model=model,mode=mode,seed=seed,n=n,subset=k,selected=chosen,source=key,
                         rigid_diag=d,rigid_profile=r,separation=separation(Y),**probe(X,Y,rng)))
    write('affine',rows,out)
    summary=[]
    for m,t,n,s in sorted({(x['model'],x['mode'],x['n'],x['source']) for x in rows}):
        z=[x for x in rows if (x['model'],x['mode'],x['n'],x['source'])==(m,t,n,s)]
        sample=[x for x in z if x['selected']]
        summary.append(dict(model=m,mode=t,n=n,source=s,banks=len(z),total=len(z)*n,
                    **{a:sum(x[a] for x in z) for a in ('diag','diag_swap','profile','profile_swap','null_profile_swap')},
                    exact=sum(x['profile_swap']==n for x in z),selection=sample[0]['profile_swap'] if sample else None))
    write('bilan',summary,out)
    print('Total',len(rows),'sets',len(summary),'summaries')
    for s in summary:
        if s['mode'] in ('sgd','adam','strong'):
            print(*(s[k] for k in ['model','mode','source','n','total','profile_swap','exact','selection']))
if __name__=='__main__':
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            main(Path(td))
            for f in Path(td).glob('*.csv'):assert f.read_bytes()==(HERE/f.name).read_bytes()
    else:main(HERE)
