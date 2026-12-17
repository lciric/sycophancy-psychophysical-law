"""C217. Independent direct Walsh-Hadamard calculation in integer units, per column."""
from base217 import *
def energy(Y,x):
    codes=[i for i in range(7) if len({(z>>i)&1 for z in Y})>1]
    assert len(codes)==6
    v=[None]*64
    for z,b in zip(Y,x):
        j=sum(((z>>k)&1)<<i for i,k in enumerate(codes))
        assert v[j] is None
        v[j]=b
    for a in range(6):
        w=1<<a
        for i in range(64):
            if not (i&w):v[i],v[i+w]=v[i]+v[i+w],v[i]-v[i+w]
    E=[sum(z*z for i,z in enumerate(v) if i.bit_count()==k) for k in range(7)]
    assert sum(E)==64*dot(x,x)
    return [sum(E[i+1:]) for i in range(6)]
def main():
    G=group(read('front'),'model','face');H=[];J=[];L=[]
    for (t,k),X,Z,Y in tables():
        for r in G.get((str(t),str(k)),[]):
            i,j=int(r['i']),int(r['j'])
            A=Y.copy();A[i],A[j]=A[j],A[i]
            P=[];B=[]
            for x in zip(*X):
                a=energy(A,x);b=energy(Y,x)
                assert a[0]==b[0]
                P.append([v-w for v,w in zip(a,b)]);B.append(b)
            for d in range(1,6):
                V=[u[d] for u in P]
                assert sum(V)==int(r['delta'+str(d)])
                if r['pareto']=='0':continue
                assert sum(V)<0
                rho=F(-sum(V),sum(map(abs,V)))
                J.append(dict(model=t,face=k,i=i,j=j,degree=d,delta=string(V),
                       better=sum(v<0 for v in V),worse=sum(v>0 for v in V),radius=str(rho),decimal=rnd(rho),
                       first=sum(V[:8]),last=sum(V[8:])))
            if r['pareto']=='0':continue
            for tag,groups in [('four',[sum(([2*n,2*n+1] for n in group0),[]) for group0 in itertools.combinations(range(8),4)]),
                  ('one',list(itertools.product(*[(2*n,2*n+1) for n in range(8)]))),
                  ('omit',[[a for a in range(16) if a//2!=n] for n in range(8)])]:
                R=[[sum(P[n][d] for n in g) for d in range(1,6)] for g in groups]
                H.append(dict(model=t,face=k,i=i,j=j,kind=tag,n=len(R),better=sum(max(v)<0 for v in R),worse=sum(min(v)>0 for v in R),
                           mixed=sum(min(v)<=0<=max(v) for v in R),affine=sum(v[0]<0 for v in R)))
            den=sum(sum(b[1:]) for b in B)
            L.append(dict(model=t,face=k,i=i,j=j,policy_i=Y[i],policy_j=Y[j],
              dirichlet=rnd(F(sum(sum(x) for x in P),sum(sum(b) for b in B))+1),
              tails=rnd(F(sum(sum(x) for x in P),den)+1)))
    emit('poids',J);emit('parties',H);emit('bruit',L)
    for r in H+L:print(*r.values())
if __name__=='__main__':main()
