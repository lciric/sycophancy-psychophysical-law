"""C216. Rebuild the C215 panel identity from source, fractions scaled to integers."""
from base216 import *
from complet import np,allfaces
def aligned():
    G=group(read('sommets',S),'model','face')
    rng=np.random.default_rng(20261217)
    for t in range(3):
        for k,X,y in allfaces(t):
            r=rng.permutation(len(y));V=X[r];truth=y[r]
            W=np.stack([rng.permutation(a) for a in V.T],axis=1)
            rows=G[str(t),str(k)]
            assert [int(r['truth']) for r in rows]==truth.tolist()
            assert [int(r['row']) for r in rows]==list(range(64))
            yield t,k,V,truth,rows,W
def main():
    H=[]
    for t,k,V,truth,rows,_ in aligned():
        for i,(v,z) in enumerate(zip(V,rows)):
            X=[int(x*scale) for x in v]
            assert all(x/scale==a for x,a in zip(X,v))
            H.append(dict(model=t,face=k,row=i,code=z['predicted'],truth=z['truth'],raw=string(X)))
    emit('table',H)
if __name__=='__main__':main()
