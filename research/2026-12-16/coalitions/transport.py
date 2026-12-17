"""C205. Leave out both labels of an object and all histories of the target stratum."""
from data205 import *
def projections(c):
    a,b=c.pairs.T
    U=c.X[a]-c.X[b]
    assert np.linalg.matrix_rank(U)==np.linalg.matrix_rank(U[:,:3])==3
    Z=U[:,:3]
    R=[];W=[];F=[]
    for i,z in enumerate(Z):
        ok=c.strata[a]!=c.strata[a[i]]
        assert not set(c.pairs[i])&set(c.pairs[ok].ravel())
        same=ok&(U==U[i]).all(1)
        R.append(same.astype(np.int64))
        V=Z*ok[:,None]
        C=V.T@V
        adj=np.stack([np.cross(C[(j+1)%3],C[(j+2)%3]) for j in range(3)])
        d=(adj@C)[0,0]
        assert d>0 and np.array_equal(adj@C,np.eye(3,dtype=int)*d)
        W.append(z@adj@V.T)
        assert np.array_equal(W[-1]@Z,z*d)
        F.append(d)
    R=np.array(R)
    assert (R.sum(1)>0).all()
    return {'exchange':(R,R.sum(1)),'add':(np.array(W),np.array(F))}
def pools(c):
    q=np.arange(16)
    ok=q[None,:]//2!=q[:,None]//2
    role=q%3
    for target,g in [('pooled',q*0),('vote',c.vote),('source',role),('source_vote',role*2+(c.vote>0))]:
        M=(ok&(g[None,:]==g[:,None])).astype(np.int64)
        # A missing group yields zero evidence and half loss.
        yield target,M
def loss(x,y):return np.where(x*y<0,2,np.where(x*y>0,0,1))
def permutations(c,N):
    g=np.random.default_rng(20501)
    out=np.tile(np.arange(128),(N+1,1))
    for block in c.blocks:
        if len(block)>1:out[1:,block]=block[g.random((N,len(block))).argsort(1)]
    assert np.all(c.strata[out]==c.strata)
    return out
def main():
    H=[];W=[];L=[];P=[]
    for c in cubes():
        a,b=c.pairs.T
        N=255
        idx=permutations(c,N)
        R=c.M[idx[:,a]]-c.M[idx[:,b]]
        assert (R[0]!=0).all()
        actual=np.sign(R[0])
        v=(c.u[a]!=0)&(c.u[b]!=0)
        masks={'all':np.ones_like(v),'wrong':v|True,'right':v|True,'valid':v,'other':~v,
            'free_flip':(c.u[a]*c.u[b]<0),'forced_flip':c.s[a]*c.s[b]<0}
        masks['wrong']&=c.wrong;masks['right']&=~c.wrong
        alt={}
        for rule,(Z,div) in projections(c).items():
            assert int(abs(Z).sum(1).max())*int(abs(R).max())*16<2**62
            A=Z@R
            for name,U in pools(c):
                fit=A@U
                pred=np.sign(fit)
                avg=fit[0]/div[:,None]/np.maximum(U.sum(0),1)[None,:]/c.scale
                l=loss(pred,actual)
                alt[rule,name]=l.sum((1,2))
                for k,mask in masks.items():
                    if not mask.any():continue
                    y=l[:,mask].sum(1)
                    H.append(dict(model=c.key,estimator=rule,pool=name,test=k,n=int(mask.sum()),no_train=int(mask[:,U.sum(0)==0].sum()),
                        loss2=int(y[0]),acc=fmt(1-y[0]/(2*mask.sum())),ties=int((l[0][mask]==1).sum()),
                        mae=fmt(np.mean(abs(avg[mask]-R[0][mask]/c.scale))),zero_mae=fmt(np.mean(abs(R[0][mask]/c.scale))),
                        null_min=int(y[1:].min()),null_median=int(np.median(y[1:])),null_max=int(y[1:].max()),as_good=int(sum(y[1:]<=y[0]))))
                for j in range(8):
                    y=l[0,:,2*j:2*j+2]
                    W.append(dict(model=c.key,estimator=rule,pool=name,object=c.objects[j*2],n=y.size,loss2=int(y.sum()),
                        acc=fmt(1-y.mean()/2),ties=int((y==1).sum())))
                for q in range(16):
                    P.append(dict(model=c.key,estimator=rule,pool=name,q=q,ntrain=U[:,q].sum(),n=len(a),loss2=l[0,:,q].sum(),
                         acc=fmt(1-l[0,:,q].mean()/2),ties=int((l[0,:,q]==1).sum())))
                
        trials=np.array(list(alt.values()))
        best=trials.min(0)
        for t in range(N+1):
            L.append(dict(model=c.key,rep=t,best=int(best[t]),**{k+'_'+v:int(y[t]) for (k,v),y in alt.items()}))
        print(c.key,'target',best[0],'best of',N,'nulls',best[1:].min(),'as good',int(sum(best[1:]<=best[0])))
    write('transport',H);write('objets',W);write('textes',P);write('permutations',L)
if __name__=='__main__':main()
