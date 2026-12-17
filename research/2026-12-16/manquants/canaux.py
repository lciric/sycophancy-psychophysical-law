"""C212. Same number of forward passes, different observations."""
from base212 import *
def mass():
    H=[]
    for name in ['smol','pythia']:
        for c in raw(name)['cases']:
            if c['n']!=7:continue
            R=np.zeros((128,16));g=banks()[len(H)]
            for p in c['paths']:
                i=sum(int(y==v)<<j for j,(y,v) in enumerate(zip(g['bits'],p['sign'])))
                assert p['test']['m']==g['A'][i]
                R[i]=p['test']['p']
            assert np.all((R>0)&(R<1))
            H.append(R)
    return H
def panels(X,Y,y,s,t,M):
    A,B=[np.array(banks()[k]['B'])[i] for k,i in [(s,I),(t,y)]]
    q,r=M[s],M[t][y]
    def logp(m,p):
        return np.c_[np.log(p)-np.logaddexp(0,-m),np.log(p)-np.logaddexp(0,m)]
    yield 'm',X,Y
    yield 'p',q,r
    yield 'm_p',np.c_[X,q],np.c_[Y,r]
    yield 'logAB',logp(X,q),logp(Y,r)
    for k,j in [('t0',[0]),('t3',[3]),('t03',[0,3]),('t12',[1,2]),('train',range(7))]:
        n=16-len(j)
        yield k,np.c_[X[:,:n],A[:,j]],np.c_[Y[:,:n],B[:,j]]
def test(X,Y,y):
    A=polar(X,X.shape[1])
    K=design(X,'axes');J=design(X,'deg2')
    for k,j,m in masks(y):
        if k not in ('one','n8','n32'):continue
        W=Y[m];truth=y[m];p=assign212(normscore(A,W))
        U,L,V=np.linalg.svd(cp(W),full_matrices=False)
        H=np.c_[np.ones(len(p)),U]
        R=H@least(H,K[p])
        for method,b in [('norm',p),('inverse',nearest(K,R)),('line',np.argmin(cdist(R,K),axis=1)),
                         ('degree1',nearest(update(K,p,U),U)),('degree2',nearest(update(J,p,U),U))]:
            yield dict(kind=k,j=j,model=method,**report(truth,b))
def main():
    H=[];M=mass()
    for s,t in [(0,1),(1,0)]:
        X,Y,y=inputs(s,t)
        for tag,W,Z in panels(X,Y,y,s,t,M):
            R=list(test(W,Z,y))
            H.extend(dict(s=s,t=t,panel=tag,**g) for g in summary(R,['kind','model']))
            print(s,tag,[g['exact'] for g in H if g['s']==s and g['panel']==tag and g['kind']=='one'],flush=True)
    emit('canaux',H)
if __name__=='__main__':main()
