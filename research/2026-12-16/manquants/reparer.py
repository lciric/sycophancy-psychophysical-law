"""C212. Refit on inferred complete pairs, excluding one-sided histories."""
from canaux import *
def stage(X,Y):
    p=assign212(normscore(polar(X,X.shape[1]),Y))
    U=np.linalg.svd(cp(Y),full_matrices=False)[0]
    K=design(X,'axes')
    return p,nearest(update(K,p,U),U),nearest(K,np.c_[np.ones(len(p)),U]@least(np.c_[np.ones(len(p)),U],K[p]))
def parts(p):
    rows=np.full(128,-1)
    rows[p]=np.arange(len(p))
    j=weak[(rows[weak]>=0)&(rows[weak^9]>=0)]
    solo=np.where((((p&9)==1)|((p&9)==8))&(rows[p^9]<0))[0]
    return rows,j,solo
def pairtest(p,Y):
    rows,j,solo=parts(p)
    ix=rows[j];iy=rows[j^9]
    allpair=np.r_[ix,iy]
    sgn=np.r_[np.ones(len(ix)),-np.ones(len(iy))]
    K=(p[solo]&118)|1
    def lift(v):
        q=p.copy();q[solo]=np.where(v>0,K,K^9)
        assert len(np.unique(q))==len(p)
        return q
    def evalpair(X):
        W=np.c_[np.ones(len(p)),X]
        return lift(W[solo]@least(W[allpair],sgn))
    if len(j)<2 or not len(K):
        for t in ['pairs','anchors','mid','loo','total']:yield t,p
        return
    yield 'pairs',evalpair(Y)
    def anchor(q):
        a,b=rows[q^1],rows[q^8]
        return (a>=0)&(b>=0),(Y[a]+Y[b])/2
    valid,A=anchor(j);ok,B=anchor(K)
    for n in ('anchors','mid'):
        d=(Y[ix]-Y[iy])/2
        mu=(Y[ix]+Y[iy])/2
        if n=='anchors' and sum(valid)>1:
            W=Y.copy();W[ix]-=A;W[iy]-=A;W[solo]-=B
            h=np.r_[ix[valid],iy[valid]];w=np.c_[np.ones(len(p)),W]
            z=w[solo]@least(w[h],sgn[np.tile(valid,2)])
            yield n,lift(np.where(ok,z,Q[p[solo],0]))
        elif n=='mid':
            W=cp(mu)
            h=np.linalg.pinv(W.T@W,rcond=1e-8)@d.mean(0)
            center=mu.mean(0)
            if sum(valid)>0:center=np.where(ok[:,None],B+(mu-A)[valid].mean(0),center[None,:])
            yield n,lift((Y[solo]-center)@h)
        else:yield n,p
    for name in ['loo','total']:
        m=np.ones(len(p),bool)
        if name=='loo':m[solo]=False
        W=np.c_[np.ones(len(p)),Y]
        yield name,lift(W[solo]@least(W[m],(Q[p[m],0]-Q[p[m],3])/2))
def main():
    H=[];M=mass()
    for s,t in [(0,1),(1,0)]:
        X,Y,y=inputs(s,t)
        for tag,W,Z in panels(X,Y,y,s,t,M):
            if tag not in ('m','m_p','logAB','t03','train'):continue
            R=[]
            for k,j,m in masks(y):
                if k not in ('one','n8','n32'):continue
                for a,p in zip(['norm','degree1','inverse'],stage(W,Z[m])):
                    for method,q in pairtest(p,Z[m]):
                        R.append(dict(kind=k,j=j,model=a+'_'+method,**report(y[m],q)))
            H.extend(dict(s=s,t=t,panel=tag,**g) for g in summary(R,['kind','model']))
            v=[g for g in H if g['s']==s and g['panel']==tag and g['kind']=='one']
            print(s,tag,sorted([(g['errors'],g['model']) for g in v])[:5],flush=True)
    emit('reparer',H)
if __name__=='__main__':main()
