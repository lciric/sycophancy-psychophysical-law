"""C213. Subcube identification with a measured initial point. Calibration and evaluation separate."""
from inverse213 import *
from base212 import load_pair,banks,calibrate,polar,lift,cp,match,I,Q
from scipy.spatial.distance import cdist
def faces():
    for k in range(7):
        for v in (0,1):yield 2*k+v,I[((I>>k)&1)==v]
def prep(s,t,extra):
    X,x,Y,y=load_pair(s,t,11379)
    def common(W,i,k):
        b=banks()[k]
        base=np.r_[b['base'][:16-len(extra)],np.array(b['init'])[list(extra)]]
        J=np.array(b['B'])[i]
        Z=np.c_[W[:,:16-len(extra)],J[:,list(extra)]]
        return Z,J,base
    X,B,u=common(X,x,s);Y,C,v=common(Y,y,t)
    z=calibrate(B,banks()[s]['bits']);assert np.array_equal(x,z)
    return X[np.argsort(z)],u,Y,v,y
def rel(x):return x/np.linalg.norm(x)
def inspect(X,b,Y,a):
    R=[];T=rel(Y-a);H=lift(Y);g=rel(Y.mean(0)-a)
    for k,j in faces():
        M=X[j];Z=polar(M,M.shape[1])
        q=match(-Y@Z.T)
        L=lift(M);W=rel(M-b)
        d=match(cdist(H,L,'sqeuclidean'))
        r=match(cdist(T,W,'sqeuclidean'))
        R.append(dict(k=k,q=j[q],zero=j[d],origin=j[r],
            mean=np.linalg.norm(g-rel(M.mean(0)-b)),raw=np.linalg.norm(Y.mean(0)-M.mean(0)),
            centered=np.linalg.norm(H-L[d]),anchored=np.linalg.norm(T-W[r]),
            spectral=np.linalg.norm(L.T@L-H.T@H)))
    return R
def main():
    fake=Q.astype(float)*2
    for j in range(7):
        a,b=[fake[z] for k,z in faces() if k//2==j]
        assert np.array_equal(cp(a),cp(b))
    H=[]
    for panel,extra in [('external',[]),('t03',[0,3]),('train',list(range(7)))]:
        for s,t in [(0,1),(1,0)]:
            X,b,Y,a,y=prep(s,t,extra)
            for k,face in faces():
                ix=np.isin(y,face);truth=y[ix]
                R=inspect(X,b,Y[ix],a)
                for mode in ('mean','raw','centered','anchored','spectral','given'):
                    g=min(R,key=lambda r:r[mode]) if mode!='given' else R[k]
                    H.append(dict(panel=panel,s=s,t=t,k=k,method=mode,predicted=g['k'],right=int(k==g['k']),
                              sign_axis=int(k//2==g['k']//2),rows=int(sum(g['q']==truth)),
                              exact=int(np.array_equal(g['q'],truth)),direct=int(sum(g['zero']==truth)),
                              start=int(sum(g['origin']==truth))))
    from commun213 import group
    W=[]
    for k,G in group(H,'panel','s','method').items():
        W.append(dict(zip(('panel','s','method'),k),n=len(G),**{a:sum(v[a] for v in G) for a in ('sign_axis','right','rows','exact','direct','start')}))
    emit('faces',H);emit('bilan_faces',W)
    for r in W:
        if r['panel']=='t03':print(r['s'],r['method'],r['right'],r['rows'],r['exact'])
if __name__=='__main__':main()
