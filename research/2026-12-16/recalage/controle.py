"""C217. Check exact lower and upper bounds, and the full angular score for each surviving swap."""
from base217 import *
from graphe import verify
def main():
    R=group(read('libres'),'model','face','i','j')
    H=[]
    expected={(z['model'],z['face'],z['i'],z['j']) for z in read('ouverts')}
    assert set(R)==expected
    for (t,k),X,Z,Y in tables():
        if t==2:continue
        for (m,f,i,j),C in R.items():
            if (int(m),int(f))!=(t,k):continue
            u,v=int(i),int(j)
            M=matrix(X);W=Z.copy();W[u],W[v]=W[v],W[u]
            r=F(next(x['radius'] for x in read('graphe',S) if int(x['model'])==t and int(x['face'])==k))
            d,_=verify(X,W,C);d/=scale
            a,b=score(M,list(directions(Z).values()))
            p,q=score(M,list(directions(W).values()))
            assert p*b>=a*q
            H.append(dict(model=t,face=k,i=i,j=j,initial=r,alternative=d,ratio=rnd(d/r),collision=int(d<=r)))
    for z in H:print(*z.values(),flush=True)
    emit('controle',H)
if __name__=='__main__':main()
