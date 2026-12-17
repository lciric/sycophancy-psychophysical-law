"""C216. Use only signed raw dot products between parallel differences in the proposed cube."""
from base216 import *
def directions(Z):
    P=defaultdict(list)
    for i,j in pairs(64):
        if Z[i]<Z[j]:i,j=j,i
        v=tuple((a-b)//2 for a,b in zip(Z[i],Z[j]))
        P[v].append((i,j))
    assert len(P)==364 and all(len(e)==2**(6-sum(map(abs,d))) for d,e in P.items())
    return P
def matrix(X):
    C=[tuple(a-b for a,b in zip(x,X[0])) for x in X]
    return [[dot(a,b) for a in C] for b in C]
def ip(M,i,j,a,b):
    return M[i][a]+M[j][b]-M[i][b]-M[j][a]
def check(X,Z,orders):
    M=matrix(X);P=directions(Z)
    V=[]
    for d in orders:
        bad=0;least=2.;n=0
        for v,E in P.items():
            if sum(map(abs,v))!=d:continue
            for (i,j),(a,b) in itertools.combinations(E,2):
                n+=1;p=ip(M,i,j,a,b);bad+=p<=0
                least=min(least,p/math.sqrt(ip(M,i,j,i,j)*ip(M,a,b,a,b)))
        V.append(dict(order=d,n=n,bad=bad,worst=rnd(least)))
    return V
def main():
    H=[];W=[]
    for (t,k),X,Z,_ in tables():
        for r in check(X,Z,range(1,6)):
            H.append(dict(model=t,face=k,**r))
    for (t,d),G in group(H,'model','order').items():
        W.append(dict(model=t,order=d,n=G[0]['n'],valid=sum(r['bad']==0 for r in G),
                         bad=sum(r['bad'] for r in G),worst=min(r['worst'] for r in G)))
        print(*W[-1].values())
    emit('angles',H);emit('produits',W)
if __name__=='__main__':main()
