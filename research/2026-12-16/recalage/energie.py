"""C217. Exact squared residual criterion after re-fitting every column for every exchange."""
from base217 import *
def energy(X,Z):
    # 64 * residual sum of squares. Intercept is orthogonal to the six signs.
    return sum(64*dot(t,t)-sum(t)**2-sum(dot(z,t)**2 for z in zip(*Z)) for t in zip(*X))
def criterion(X,Z):
    M=matrix(X)
    return score(M,list(directions(Z).values()))
def main():
    H=[];W=[];L=[]
    C=group(read('controle'),'model','face')
    for (t,k),X,Z,Y in tables():
        if t==2:continue
        E=energy(X,Z)
        vec=[[dot(z,a) for a in zip(*X)] for z in zip(*Z)]
        B=[]
        for i,j in pairs(64):
            d=[x-y for x,y in zip(X[i],X[j])]
            u=[a-b for a,b in zip(Z[i],Z[j])]
            change=2*sum(v*dot(w,d) for v,w in zip(u,vec) if v)-dot(d,d)*dot(u,u)
            B.append((change,i,j))
        best,i,j=min(B)
        A=Z.copy();A[i],A[j]=A[j],A[i]
        assert energy(X,A)==E+best
        H.append(dict(model=t,face=k,n=len(B),lower=sum(d<0 for d,i,j in B),equal=sum(d==0 for d,i,j in B),
                      factor=rnd((E+best)/E),i=i,j=j,policy_a=Y[i],policy_b=Y[j]))
        for z in C.get((str(t),str(k)),[]):
            i,j=int(z['i']),int(z['j'])
            A=Z.copy();A[i],A[j]=A[j],A[i]
            p,q=criterion(X,Z);a,b=criterion(X,A)
            assert a*q>=b*p
            e=energy(X,A)
            def co(x,y):return rnd(math.copysign(math.sqrt(abs(x/y)),x))
            F0=[rnd(energy([x[g:g+8] for x in X],A)/energy([x[g:g+8] for x in X],Z)) for g in [0,8]]
            L.append(dict(model=t,face=k,i=i,j=j,policy_a=Y[i],policy_b=Y[j],h=(Y[i]^Y[j]).bit_count(),
              wrong=sum((Y[u]^Y[v]).bit_count()!=sum(c!=d for c,d in zip(A[u],A[v])) for u,v in pairs(64)),
              radius=z['ratio'],cos0=co(p,q),cos1=co(a,b),equal=int(a*q==b*p),better=int(a*q>b*p),
              energy=rnd(e/E),first=F0[0],last=F0[1]))
    for (t,),G in group(H,'model').items():
        W.append(dict(model=t,n=sum(r['n'] for r in G),changes=sum(r['lower'] for r in G),ties=sum(r['equal'] for r in G),
                   faces=sum(r['lower']>0 for r in G),best=min(r['factor'] for r in G)))
    emit('energie',H);emit('bilan',W);emit('collisions',L)
    for z in W+L:print(*z.values(),flush=True)
if __name__=='__main__':main()
