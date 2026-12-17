"""C212. Reverse the fit, change the metric or complete the catalogue."""
from base212 import *
def variants(X,A,H,Y,p):
    yield 'norm',p
    U,L,V=np.linalg.svd(cp(Y),full_matrices=False)
    D=np.c_[np.ones(len(p)),U]
    for k,h in H.items():
        fit=update(h,p,Y)
        missing=np.setdiff1d(I,p,assume_unique=True)
        for tag,W in [('plain',fit[missing])]:
            aug=np.vstack([Y,W])
            yield 'fill_'+k,assign212(cp(aug)@A.T)[:len(p)]
        for t in (0.5,1):
            Z=V.T/L**t
            yield 'f'+str(t)+'_'+k,nearest(fit@Z,Y@Z)
        if k not in ('deg2','raw'):
            yield 'reverse_'+k,nearest(h,D@least(D,h[p]))
            yield 'labels_'+k,np.argmin(cdist(D@least(D,h[p]),h),axis=1)
    for k in (6,7,16):
        Z=polar(X,k)
        yield 'unit_'+str(k),nearest(Z,U[:,:k]@V[:k])
        yield 'test_'+str(k),assign212(normscore(Z,Y))
def run(X,Y,y):
    A=polar(X,16);H={k:design(X,k) for k in ['raw','axes','deg2']}
    for k,j,m in masks(y):
        if k not in ('one','n8','n32'):continue
        W=Y[m];truth=y[m];p=assign212(normscore(A,W))
        for t,q in variants(X,A,H,W,p):
            yield dict(kind=k,j=j,model=t,**report(truth,q))
def main():
    R=[]
    for s,t in [(0,1),(1,0)]:
        R.extend(dict(s=s,t=t,**v) for v in run(*inputs(s,t)))
    G=summary(R,['s','t','kind','model'])
    emit('sens',G)
    for method in dict.fromkeys(r['model'] for r in G):
        print(method,*[str(r['exact'])+'/'+str(r['errors']) for r in G if r['model']==method])
if __name__=='__main__':main()
