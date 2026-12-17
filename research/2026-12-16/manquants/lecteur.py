"""C212. A decoder with no target calibration table. Scoring kept outside."""
from base212 import *
def catalogue(train,votes,source):
    ids=calibrate(train,votes)
    A=polar(source[np.argsort(ids)],source.shape[1])
    return A,ids
def decide(A,Y):
    # The design has one intercept and all seven signs. A is ordered by predicted policy.
    assert len(Y)<=128 and len(Y)>16
    U,L,V=np.linalg.svd(cp(Y),full_matrices=False)
    assert L[-1]>L[0]*1e-10
    p=assign212(cp(Y)@A.T-((A@V.T)**2)@L/2)
    H=np.c_[np.ones(128),Q]
    a=nearest(update(H,p,U),U)
    anchored=np.zeros(128,bool);anchored[a]=True
    ix=((a&9)==1)|((a&9)==8)
    solo=ix & ~anchored[a^9]
    W=np.c_[np.ones(len(Y)),Y]
    z=(Q[a,0]-Q[a,3])/2
    b=a.copy()
    if solo.any() and (ix & ~solo).sum()>=4:
        prediction=W[solo]@least(W[~solo],z[~solo])
        b[solo]=(a[solo]&118)|np.where(prediction>0,1,8)
    assert len(np.unique(b))==len(Y)
    return b,a,p
def decode(train,votes,source,target,merge=True):
    A,ids=catalogue(train,votes,source)
    if merge:
        W,r=np.unique(target,axis=0,return_inverse=True)
        return decide(A,W)[0][r.reshape(-1)]
    return decide(A,target)[0]
def blocks(s,t,j=(0,3),seed=212):
    X,x,Y,y=load_pair(s,t,seed)
    B,C=(np.array(banks()[k]['B'])[i] for k,i in [(s,x),(t,y)])
    n=16-len(j)
    return B,banks()[s]['bits'],np.c_[X[:,:n],B[:,j]],np.c_[Y[:,:n],C[:,j]],x,y
def checks(y):
    rng=np.random.default_rng(212001)
    for i in I:yield 'one',int(i),y!=i
    for n in (8,16,32,64):
        g=np.random.default_rng(212000+n)
        for i in range(128):yield 'n'+str(n),i,~np.isin(y,g.choice(I,n,replace=False))
    for j in range(7):
        for v in [0,1]:yield 'fixed',2*j+v,(y>>j)&1==v
    for i in [1,8]:yield 'half_pair',i,(y&9)!=i
def first():
    b=Q.astype(float)
    assert np.array_equal(calibrate(b,np.ones(7)),I)
    assert np.array_equal(calibrate(b[:,::-1],np.ones(7)),np.array([int(format(i,'07b')[::-1],2) for i in I]))
def main():
    first();R=[];Z=[];J=[]
    for s,t in [(0,1),(1,0)]:
        B,v,X,Y,x,y=blocks(s,t)
        A,order=catalogue(B,v,X)
        assert np.array_equal(x,order)
        Y3=blocks(s,2)[3];y3=blocks(s,2)[-1];Y3=Y3[np.argsort(y3)][y]
        center=X.mean(0)
        def rejected(W):return np.linalg.norm(W-center,axis=1)>2*np.max(np.linalg.norm(X-center,axis=1))
        assert (len(Y),len(Y3))==(128,128)
        for k,j,m in checks(y):
            z,a,p=decide(A,Y[m])
            R.append(dict(s=s,t=t,kind=k,j=j,stage0=int(sum(p!=y[m])),stage1=int(sum(a!=y[m])),**report(y[m],z)))
            if k!='one':continue
            w=Y.copy();truth=y.copy()
            w[~m]=Y[y==(j^1)];truth[~m]=j^1
            q=decode(B,v,X,w)
            assert np.array_equal(q[m],z) and q[~m]==q[y==(j^1)]
            for tag,D,labels in [('copy',w,truth),('other',Y3,y),('swap',X[np.argsort(x)][y],y)]:
                W=Y.copy();W[~m]=D[~m]
                d=decide(A,W)[0]
                out=rejected(W)
                assert np.array_equal(out[m],rejected(Y[m]))
                J.append(dict(s=s,t=t,kind=tag,j=j,errors=int(sum(d!=labels)),outside=int(out[~m][0]),
                              others=int(out[m].sum()),untouched_errors=int(sum(d[m]!=labels[m])),
                              isolated=int(out[~m][0] and not out[m].any()),corrected=int((q==truth).all()) if tag=='copy' else ''))
        u=summary([r for r in R if r['s']==s],['s','t','kind']);Z.extend(u)
        print(s,[(r['kind'],r['exact'],r['errors']) for r in u],flush=True)
        for key,G in group([r for r in J if r['s']==s],'kind').items():
            print(key,[sum(bool(r[k]) for r in G) for k in ('errors','outside','others','untouched_errors','isolated','corrected')],flush=True)
    emit('masques',R);emit('totaux',Z);emit('intrus',J)
if __name__=='__main__':main()
