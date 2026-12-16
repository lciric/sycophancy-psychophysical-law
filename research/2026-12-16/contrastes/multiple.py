"""C200. Search positive combinations of the cuts. Finite verified witnesses only."""
from couverture import *
from preuves200 import rows
from itertools import product,combinations

def setup(Z):
    C=rows('couverture')
    M=sorted(set(int(z['pair']) for z in C))
    maximal=[m for m in M if not any((n|m)==n and n!=m for n in M)]
    sets=[g for g in combinations(maximal,3) if g[0]|g[1]|g[2]==4095]
    print('maximal covers',sets,flush=True)
    assert len(sets)==1
    pools=[[i for i,z in enumerate(C) if int(z['pair'])==m] for m in sets[0]]
    grid=[Q(z['hi']) for z in C]
    I,J=np.triu_indices(36,1)
    H=[];P=[]
    for _,X,Y in Z:
        A,d=exact(X);G=cost(A,Y)
        H.append((G[I,J]+G[J,I])/d)
        steps,D=directions(A.astype('int64'),Y,1)
        knots=[Q(int(z),d) for z in steps]
        L=np.r_[D[:,I,J]+D[:,J,I],np.zeros((1,len(I)),dtype=int)]
        P.append(L[[bisect_left(knots,z) for z in grid]])
    return C,pools,np.array(H,dtype=float),np.array(P,dtype='int16')

def search3(Z):
    C,pools,H,P=setup(Z)
    rng=np.random.default_rng(200)
    w=np.array([v for v in product((1,2,3,4,6,9,16,32,64),repeat=3) if math.gcd(*v)==1],dtype='int64')
    best=None;report=0
    for it in range(1200):
        ix=[int(rng.choice(p)) for p in pools]
        U=P[:,ix,:].transpose(0,2,1)
        ok=np.ones(len(w),dtype=bool)
        for mask in U:
            valid=mask[(mask<0).any(axis=1)]
            valid=np.unique(valid,axis=0)
            ok&=(w@valid.T<0).any(axis=1)
            if not ok.any():break
        if not ok.any():continue
        ww=w[ok];report+=1
        # Max admissible loss per unit of added one-sided range over this discrete witness set.
        ss=np.full(len(ww),np.inf)
        for mask,g in zip(U,H):
            order=np.flatnonzero((mask<0).any(axis=1))
            R=-mask[order,:]/g[order,None]
            ss=np.minimum(ss,(ww@R.T).max(axis=1))
        slopes=ss/ww.sum(axis=1)
        t=slopes.argmax()
        if best is None or slopes[t]>best[0]:best=slopes[t],ix,ww[t].tolist()
        if report>=30:break
    print('solutions',report,'top',best,flush=True)
    if not best:return
    return [(Q(C[i]['lo']),Q(C[i]['hi']),q) for i,q in zip(best[1],best[2])]
def certify(Z,K,out):
    base=[]
    for tag,X,Y in Z:
        A,d=exact(X);H=cost(A,Y)
        # Each chosen interval is empty of all absolute values in all twelve sources.
        C=np.zeros_like(A)
        for a,b,q in K:
            assert not np.any((abs(A)>a*d)&(abs(A)<b*d))
            C+=q*np.sign(A)*(abs(A)>=b*d)
        R=cost(C,Y)
        pool=[]
        for i,j in combinations(range(len(X)),2):
            h,r=H[i,j]+H[j,i],R[i,j]+R[j,i]
            if r<0:pool.append((Q(h,-int(r)*d),i,j,Q(h,d),int(r)))
        assert pool
        v,i,j,h,r=min(pool)
        base.append(dict(**tag,low_index=i,high_index=j,before=str(h),slope=r,critical=str(v)))
    alpha=max(Q(z['critical']) for z in base)*Q(101,100)
    for z in base:
        g=Q(z['before'])+alpha*z['slope']
        assert g<0
        z['after']=str(g)
    L=[dict(low=str(a),high=str(b),increment=str(alpha*q)) for a,b,q in K]
    print('steps',L,'total',float(sum(alpha*q for a,b,q in K)),flush=True)
    write('multiple',L,out);write('rivaux',base,out)
def main(out):
    Z=[(k,X,Y) for k,X,Y in samples() if k['n']==36]
    K=search3(Z)
    if K:certify(Z,K,out)
if __name__=='__main__':run(main,['multiple','rivaux'])
