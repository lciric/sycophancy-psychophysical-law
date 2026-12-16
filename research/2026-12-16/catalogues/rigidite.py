"""C198. Exact certificate for generic affine correction of an unknown bit AND unknown row order. No numerical packages."""
import csv,sys,hashlib,random,tempfile
from pathlib import Path
from math import isqrt
ROOT=Path(__file__).resolve().parent
MOD=2147483647
def inverse(G):
    n=len(G)
    H=[r.copy()+[int(i==j) for j in range(n)] for i,r in enumerate(G)]
    for j in range(n):
        pos=next((k for k in range(j,n) if H[k][j]%MOD),None)
        if pos==None:return None
        H[j],H[pos]=H[pos],H[j]
        z=pow(H[j][j],-1,MOD)
        H[j]=[x*z%MOD for x in H[j]]
        for k,r in enumerate(H):
            if k!=j and r[j]:H[k]=[(x-r[j]*y)%MOD for x,y in zip(r,H[j])]
    return [r[n:] for r in H]
def setup(F,p):
    X=[[1]+[(x>>j)&1 for j in range(p)] for x in F]
    G=[[sum(x*y for x,y in zip(c,d)) for c in zip(*X)] for d in zip(*X)]
    H=inverse(G)
    if H is None:return
    U=[[sum(a*b for a,b in zip(row,col))%MOD for col in H] for row in X]
    P=[[sum(a*b for a,b in zip(u,x))%MOD for x in X] for u in U]
    return U,P,H
def direct(F,p):
    h=setup(F,p)
    if h is None:return
    return tuple(h[1][k][k] for k in range(len(F)))
def signature(F,p):
    h=setup(F,p)
    if h is None:return
    U,P,H=h
    diag=[r[k] for k,r in enumerate(P)]
    yield -1,-1,tuple(diag)
    for i,x in enumerate(F):
        q=[(int(i==k)-z)%MOD for k,z in enumerate(P[i])]
        for j in range(p):
            if x^(1<<j) in F:continue
            u=[a[j+1] for a in U]
            a=H[j+1][j+1]
            b=1-2*((x>>j)&1)
            s=(1+b*u[i])%MOD
            t=(s*s+a*q[i])%MOD
            if not (a*t)%MOD:return
            g=pow(a,-1,MOD)
            l=g*pow(t,-1,MOD)%MOD
            yield i,j,tuple((d-g*r*r+l*((s*r+b*a*z)%MOD)**2)%MOD for d,r,z in zip(diag,u,q))
def certify(F,p,compare=False):
    if len(set(F))!=len(F):return 'duplicate',0
    K=1+sum((x^(1<<j)) not in F for x in F for j in range(p))
    seen=set()
    for i,j,D in signature(F,p):
        if compare:
            G=F.copy()
            if i>=0:G[i]^=1<<j
            assert direct(G,p)==D
        if len(set(D))!=len(F):return 'row_collision',len(seen)
        a=tuple(sorted(D))
        if a in seen:return 'space_collision',len(seen)
        seen.add(a)
    return ('certified' if len(seen)==K else 'singular_or_prime'),len(seen)
def search(p,n,limit):
    rng=random.Random(1980000+p*1000+n)
    for t in range(1,limit+1):
        F=rng.sample(range(2**p),n)
        # For the constructive witnesses even flips into another row are excluded by construction.
        if min((a^b).bit_count() for a in F for b in F if a!=b)<2:continue
        state,k=certify(F,p)
        if state=='certified':return F,t,k
    return [],limit,0
def write(rows,f):
    with open(f,'w',encoding='utf8',newline='') as h:
        w=csv.DictWriter(h,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
def main(out):
    assert all(MOD%k for k in range(2,isqrt(MOD)+1))
    # A simplex cannot identify its permutation. Modular identity of the fast update is checked against full inverses.
    assert certify([0,1,2,4,8],4,True)[0]=='row_collision'
    rng=random.Random(198)
    for k in range(5):
        F=rng.sample(range(128),20)
        for i,j,D in signature(F,7):
            G=F.copy()
            if i>=0:G[i]^=1<<j
            assert direct(G,7)==D
    W=[]
    for p in (7,8,9,10,11,12,13,14,15,16,17,18,19,20,24,28,32):
        for n in range(p+2,p+7):
            F,t,k=search(p,n,100 if n==p+2 else 40)
            W.append(dict(p=p,n=n,attempts=t,certified=int(bool(F)),candidates=k,rows=' '.join(map(str,F))))
            if F:
                assert k==1+n*p
                print('witness',p,n,k,flush=True)
                break
    write(W,out/'temoins.csv')
    Z=[]
    with open(ROOT/'listes.csv',encoding='utf8') as f:
        for r in csv.DictReader(f):
            F=list(map(int,r['catalogue'].split()))
            assert len(F)==int(r['n'])
            state,k=certify(F,7)
            Z.append(dict(n=r['n'],subset=r['subset'],kind=r['kind'],status=state,checked=k))
    write(Z,out/'rigidite.csv')
    print('certified',sum(r['status']=='certified' for r in Z),'/',len(Z))
if __name__=='__main__':
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            main(Path(td))
            for f in ('rigidite.csv','temoins.csv'):assert (Path(td)/f).read_bytes()==(ROOT/f).read_bytes()
    else:main(ROOT)
