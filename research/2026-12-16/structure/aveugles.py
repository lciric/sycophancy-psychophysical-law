"""C215. Explicit separation between fitting on X only and evaluating against a simulated label oracle."""
from complet import *
def predict(X):
    A=paired(X);B=binary64(X)
    a=residual(X,A);b=residual(X,B)
    P=A if a<b else B
    assert P.shape==(64,6) and len(set(map(tuple,P)))==64
    return ((P+1)/2).astype(int),'paired' if a<b else 'cube'
def main():
    H=[];W=[];Z=[]
    rng=np.random.default_rng(20261217)
    for t in range(3):
        for k,X,y in allfaces(t):
            r=rng.permutation(len(y));V=X[r];truth=y[r]
            for label,T in [('full',V),('lure',np.stack([rng.permutation(a) for a in V.T],axis=1)),('front',V[:,:8]),('back',V[:,8:])]:
                pred,name=predict(T.copy())
                d=assess(pred,truth)
                if label=='full':
                    for i,p in enumerate(pred):
                        Z.append(dict(model=t,face=k,row=i,predicted=''.join(map(str,p)),truth=truth[i]))
                H.append(dict(model=t,face=k,panel=label,chosen=name,bad=d,exact=int(d==0)))
        print('finished',t,flush=True)
    for k,G in group(H,'model','panel').items():
        W.append(dict(zip(('model','panel'),k),n=len(G),correct=sum(z['exact'] for z in G),
                      errors=sum(z['bad'] for z in G),best=min(z['bad'] for z in G),worst=max(z['bad'] for z in G)))
    emit('permuter',H);emit('controle',W);emit('sommets',Z)
    for r in W:print(*r.values())
if __name__=='__main__':main()
