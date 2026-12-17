"""C217. All row exchanges and all nested polynomial fits via exact Hamming kernels."""
from base217 import *
def kernel():
    # 64 times the orthogonal projector, including the intercept.
    T=[]
    for h in range(7):
        w=[sum((-1)**j*math.comb(h,j)*math.comb(6-h,k-j) for j in range(k+1)) for k in range(7)]
        assert sum(w)==64*int(h==0)
        T.append(list(itertools.accumulate(w)))
    return T
def polynomial(X,Z,d):
    B=list(zip(*Z))
    V=[v for j in range(d+1) for v in itertools.combinations(B,j)]
    P=[tuple(map(math.prod,zip(*r))) if r else (1,)*64 for r in V]
    return sum(64*dot(t,t)-sum(dot(v,t)**2 for v in P) for t in zip(*X))
def criterion(X,Z):
    T=kernel()
    h=[[sum(a!=b for a,b in zip(u,v)) for v in Z] for u in Z]
    # Subtract row zero for numerical size. The intercept is always present.
    X=[[v-u for v,u in zip(x,X[0])] for x in X]
    def fits(d):
        K=[[T[z][d] for z in row] for row in h]
        return [[dot(row,v) for v in zip(*X)] for row in K]
    A=[fits(d) for d in range(1,6)]
    E=[64*sum(dot(x,x) for x in X)-sum(dot(x,v) for x,v in zip(X,H)) for H in A]
    assert all(v>=w>=0 for v,w in zip(E,E[1:]))
    for i,j in pairs(64):
        v=[x-y for x,y in zip(X[i],X[j])];u=dot(v,v);k=h[i][j]
        delta=[2*(dot(v,W[i])-dot(v,W[j])-(T[0][d]-T[k][d])*u) for d,W in enumerate(A,1)]
        assert all(t+s>=0 for t,s in zip(E,delta))
        assert k%2 or delta[-1]==0
        yield i,j,k,E,delta
def main():
    H=[];W=[];L=[];Q=[]
    keep={(int(r['model']),int(r['face']),int(r['i']),int(r['j'])) for r in read('collisions')}
    for (t,k),X,Z,Y in tables():
        if t==2:continue
        N=Counter()
        for i,j,h,E,v in criterion(X,Z):
            dom=int(max(v)<=0 and min(v)<0)
            for a,x in enumerate(v,1):
                N[a,'lower']+=x<0;N[a,'equal']+=x==0
            N['pareto']+=dom
            if (t,k,i,j) in keep or dom or v[0]<=0:
                L.append(dict(model=t,face=k,i=i,j=j,h=h,pareto=dom,collision=int((t,k,i,j) in keep),
                            **{'factor'+str(d+1):rnd((e+x)/e) if e else '' for d,(e,x) in enumerate(zip(E,v))},
                            **{'delta'+str(d+1):x for d,x in enumerate(v)}))
            if (t,k,i,j) in keep or (i==0 and j==1):
                U=Z.copy();U[i],U[j]=U[j],U[i]
                assert [polynomial(X,U,d) for d in range(1,6)]==[e+x for e,x in zip(E,v)]
        for d in range(1,6):
            H.append(dict(model=t,face=k,d=d,n=2016,lower=N[d,'lower'],equal=N[d,'equal'],residual=E[d-1],pareto=N['pareto']))
    for (t,d),G in group(H,'model','d').items():
        W.append(dict(model=t,degree=d,**{u:sum(r[u] for r in G) for u in ['n','lower','equal','pareto']},
                     faces=sum(r['lower']>0 for r in G)))
    for r in W:print(*r.values(),flush=True)
    for r in L:
        if r['collision']:print(*list(r.values())[:12],flush=True)
    emit('degres',H);emit('spectre',W);emit('front',L)
if __name__=='__main__':main()
