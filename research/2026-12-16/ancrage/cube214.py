"""C214. Recover the geometry of each six-dimensional face without a source bank."""
from question import *
from base212 import load_pair
def projection(X):
    K=X-X.mean(0)
    U,S,V=np.linalg.svd(K,full_matrices=False)
    return 16*cdist(U[:,:6],U[:,:6],'sqeuclidean')
def main():
    A=Q[::2,1:]*np.arange(1,7)+np.arange(6)
    real=cdist(A,A,'hamming')*6
    assert np.max(abs(real-projection(A)))<1e-10
    assert not np.allclose(projection(A),projection(A[[1,0]+list(range(2,64))]))
    H=[];W=[]
    for t in (0,1,2):
        X,_,Y,y=load_pair(0,t,9117)
        for k,face in faces():
            ix=np.isin(y,face);truth=y[ix]
            D=projection(Y[ix])
            ideal=np.rint(cdist(Q[truth],Q[truth],'hamming')*7).astype(int)
            assert all((ideal==1).sum(1)==6)
            order=np.argsort(D,axis=1)
            neighbors=order[:,1:7]
            J=np.arange(64)[:,None]
            hit=(ideal[J,neighbors]==1).sum(1)
            e=np.triu_indices(64,1)
            good=int(sum(np.rint(D[e])==ideal[e]))
            # Input-only check. Greedy choice of an origin, its six neighbors and the six binary coordinates.
            o=0;z=neighbors[o];codes=(D[:,z]<D[:,[o]]).astype(int)
            pred=np.rint(cdist(codes,codes,'hamming')*6)
            # Fixed lure. Rotate the correspondence of observations with labels by one.
            fake=np.roll(np.roll(ideal,1,axis=0),1,axis=1)
            H.append(dict(t=t,k=k,weak=int(k//2 in (0,3)),direct=int(hit.sum()),rows=int(sum(hit==6)),
              full=int(hit.sum()==384),all_pairs=good,exact=int(good==2016),distinct=len(set(map(tuple,codes))),
              code=int(np.array_equal(ideal,pred)),lure=int((fake[J,neighbors]==1).sum())))
    for k,G in group(H,'t','weak').items():
        W.append(dict(zip(('t','weak'),k),n=len(G),**{u:sum(r[u] for r in G) for u in ['direct','rows','full','all_pairs','exact','code','lure']}))
    emit('cube',H);emit('graphes',W)
    for r in W:print(*r.values())
if __name__=='__main__':main()
