"""C200. Exact sensitivity of a fixed assignment to common monotone expansions."""
from lire import *
from fractions import Fraction as Q
from scipy.optimize import linear_sum_assignment
from scipy.special import expit
from itertools import permutations

def samples():
    for model in ['smol','pythia','third']:
        for c in read(model)['cases']:
            if c['n']!=9:continue
            R=c['paths']; Z=np.array([p['sign'] for p in R])
            X=np.array([p['train']['m'] for p in R])
            assert len(Z) in (24,36) and len(np.unique(Z,axis=0))==len(Z)
            for n in sorted({24,len(Z)}):
                yield dict(model=model,mode=c['mode'],seed=c['seed'],n=n),X[:n],Z[:n]

def cost(A,Y):
    V=A@Y.T
    return V.diagonal()[:,None]-V
def exact(X):
    B=np.array(dyadic(X),dtype=object)
    return B[:,1:],B[0,0]
def bound(G):
    n=G.shape[-1]
    if G.dtype!=object:assert int(np.max(abs(G)))*(n+1)<2**62
    u=np.zeros(G.shape[:-1],dtype=G.dtype)
    for it in range(n):
        v=np.min(G+u[...,None],axis=-2)
        if np.array_equal(u,v):return True
        u=v
    return False
def status(G):
    n=len(G)
    if not bound(G):return 'beaten'
    if not bound(n*G-(1-np.eye(n,dtype='int64'))):return 'tie'
    return 'strict'
def directions(X,Y,odd):
    levels=sorted(set(abs(v) if odd else v for v in X.ravel()))
    if odd:levels=[u for u in levels if u>0]
    else:levels=levels[1:]
    if not levels:return [],np.empty((0,len(X),len(X)),dtype='int64')
    k=np.array(levels)[:,None,None]
    B=np.where(abs(X)>=k,np.sign(X),0) if odd else (X>=k).astype('int64')
    score=B@Y.T
    return levels,np.diagonal(score,axis1=-2,axis2=-1)[:,:,None]-score
def challenge(G,D):
    # Search. A later exact all-cut check, not the numerical oracle, decides.
    n=len(G);best=None;pair=None
    for i,B in enumerate(D):
        for _ in range(500):
            C=B if best is None else best.denominator*G+best.numerator*B
            v=linear_sum_assignment(C)[1]
            a=sum(int(G[j,u]) for j,u in enumerate(v))
            b=sum(int(B[j,u]) for j,u in enumerate(v))
            if b>=0 or (best is not None and a*best.denominator+b*best.numerator>=0):break
            assert a>0
            best=Q(a,-b);pair=(i,v,a,b)
        else:raise ArithmeticError('iteration')
    if best is None:
        assert not len(D) or bound(D)
    else:
        num,den=best.numerator,best.denominator
        assert int(abs(G).max())*den+int(abs(D).max())*num<2**62
        assert bound(den*G[None,:,:]+num*D)
    return best,pair
def solve(X,Y,odd):
    A,d=exact(X)
    assert np.max(abs(A))*X.shape[1]*2<2**61
    U=A.astype('int64');G=cost(U,Y);n=len(G)
    state=status(G)
    L,D=directions(U,Y,odd)
    rec=dict(odd=odd,raw=state,cuts=len(L),radius='',exact='',knot='',rival='',base='',change='',moved='')
    if state!='strict':
        rec.update(exact='0',radius=0.)
        return rec
    best,p=challenge(G,D)
    if best is None:
        rec.update(exact='infinity',radius='infinity')
    else:
        i,v,a,b=p
        radius=(1+odd)*best/d
        rec.update(exact=str(radius),radius=float(radius),knot=str(Q(int(L[i]),d)),rival=packed(v),
                   base=str(Q(a,d)),change=b,moved=int(np.sum(v!=np.arange(n))))
    return rec
def fixed(X,Y):
    for name,A in [('raw',X),('half',expit(.5*X)),('sigmoid',expit(X)),('twice',expit(2*X)),
                   ('cubic',X+X**3),('bounded',X/(1+abs(X))),
                   ('rank',np.column_stack([np.unique(c,return_inverse=True)[1] for c in X.T]))]:
        U,d=exact(A)
        state=status(cost(U,Y.astype(object)))
        assert all(np.array_equal(np.sign(x[:,None]-x),np.sign(z[:,None]-z)) for x,z in zip(X.T,A.T))
        yield name,state
def toy():
    Y=np.array(list(itertools.product((-1,1),repeat=2)))
    assert status(cost(np.zeros_like(Y),Y))=='tie'
    assert status(cost(-Y,Y))=='beaten'
    for k in (0,1):assert solve(Y,Y,k)['exact']=='infinity'
    g=np.random.default_rng(200)
    bad=0
    for _ in range(45):
        X=g.integers(-10,11,size=Y.shape)
        v=linear_sum_assignment(-X@Y.T)[1]
        Z=Y[v]
        G=cost(X,Z)
        if status(G)!='strict':continue
        for odd in (0,1):
            L,D=directions(X,Z,odd)
            p=challenge(G,D)[0];pool=[]
            for perm in permutations(range(len(Y))):
                a=sum(int(G[i,j]) for i,j in enumerate(perm))
                b=min(sum(int(B[i,j]) for i,j in enumerate(perm)) for B in D)
                if b<0:pool.append(Q(a,-b))
            bad+=bool(pool)
            assert p==min(pool,default=None)
    assert bad>0
    print('toy checks, finite challenges',bad,flush=True)
def main(out):
    toy()
    A=[];V=[]
    for key,X,Y in samples():
        Z=dict(fixed(X,Y));V.append(dict(**key,**Z))
        for odd in (0,1):
            r=solve(X,Y,odd)
            assert r['raw']==Z['raw']
            A.append(dict(**key,**r))
        if key['n']==36:print(*key.values(),A[-2]['radius'],A[-1]['radius'],list(Z.values()),flush=True)
    write('banques',A,out);write('echelles',V,out)
if __name__=='__main__':run(main,['banques','echelles'])
