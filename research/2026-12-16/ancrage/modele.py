"""C214. Held name pairs, same four coding cells. Stronger controls for the unmasked margins."""
from predire import *
import numpy as np
def isotonic(X,Y,T):
    A=[]
    for x in sorted(set(X)):
        yy=Y[X==x];A.append([x,x,sum(yy),len(yy)])
        while len(A)>=2 and A[-2][2]*A[-1][3]>=A[-1][2]*A[-2][3]:
            b=A.pop();a=A.pop();A.append([a[0],b[1],a[2]+b[2],a[3]+b[3]])
    return np.interp(T,[t for a,b,y,n in A for t in (a,b)],[y/n for a,b,y,n in A for _ in range(2)])
def design(x,k):
    n=len(x);z=x.reshape(-1,1);u=np.ones((4*n,1));role=np.tile(np.eye(4),(n,1))
    # k uses only the first two dummy variables without the role-by-orientation interaction.
    r=np.tile(np.array([[1,1,1],[1,1,-1],[1,-1,1],[1,-1,-1]]),(n,1))
    return {'level':u,'linear':np.c_[u,z],'cubic':np.c_[u,z,z**2,z**3],'labels':role,
      'add':np.c_[r,z],'full':np.c_[role,z],'separate':np.c_[role,z*role]}[k]
def predict(X,Y,T,kind):
    if kind=='shift':return T+np.mean(Y-X)
    if kind=='four':return T+np.mean(Y-X,axis=0)
    if kind=='isotonic':return isotonic(X.ravel(),Y.ravel(),T.ravel()).reshape(T.shape)
    beta,_,rank,_=np.linalg.lstsq(design(X,kind),Y.ravel(),rcond=1e-10)
    assert rank==len(beta)
    return (design(T,kind)@beta).reshape(T.shape)
def main():
    H=[];W=[];Z=[]
    assert np.allclose(isotonic(np.arange(4),np.array([3,1,4,0]),np.arange(4)),2)
    for m in ['sft','rlvr','qwen']:
        for l in ['fr','en']:
            V=dataset(m,l);ids=sorted(set(r[0] for r in V))
            for k in ['level','linear','cubic','isotonic','shift','four','labels','add','full','separate']:
                R=[]
                for g in ids:
                    P=[]
                    for j,h in itertools.product((0,1),repeat=2):
                        train=[r for r in V if r[0]!=g and r[1:3]==(j,h)]
                        test=[r for r in V if r[0]==g and r[1:3]==(j,h)]
                        assert len(train)==10 and len(test)==2
                        def xy(C):return [np.array([r[i] for r in C],float)/U for i in [3,4]]
                        X,Y=xy(train);T,O=xy(test)
                        F0=predict(X,Y,T,k)
                        P.extend(zip(O,F0))
                    A=np.array([v[0] for v in P]);B=np.array([v[1] for v in P])
                    assert np.all(abs(B)>1.e-10)
                    H.append(dict(model=m,lang=l,method=k,block=g,sq=rnd(np.square(A-B).sum()),errors=int(np.sum((A>0)!=(B>0)))))
                    R.extend(P)
                A=np.array([v[0] for v in R]);B=np.array([v[1] for v in R])
                assert len(R)==48
                W.append(dict(model=m,lang=l,method=k,rmse=rnd(np.sqrt(np.mean((A-B)**2))),
                    errors=int(np.sum((A>0)!=(B>0))),truth=int(np.sum(A>0)),predicted=int(np.sum(B>0)),
                    observed=sum(G((a>0).astype(int)) for a in A),contrast=sum(G((b>0).astype(int)) for b in B)))
            for alt in ['linear','isotonic','labels','add','cubic','four']:
                E=[q for q in H if q['model']==m and q['lang']==l]
                a,b=[[r['sq'] for r in E if r['method']==v] for v in ('full',alt)]
                Z.append(dict(model=m,lang=l,other=alt,lower=sum(u<v for u,v in zip(a,b)),n=len(a),delta=rnd((sum(a)-sum(b))/192)))
    emit('modele',W);emit('tenus',H);emit('comparaisons',Z)
if __name__=='__main__':main()
