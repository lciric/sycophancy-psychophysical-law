"""C215. Translate or re-center scores while keeping within-panel effects exactly constant."""
from robuste import *
def centered(x):return [4*v-sum(x) for v in x]
def scan():
    P=panels();H=[]
    for a,x,y in edges():
        m,i,j,h=[a[k] for k in ('m','i','j','h')]
        first,last=[P[m,i,e,j,h][0] for e in [0,1]]
        # When letter or placement is changed, use the evidence shift for the starting letter and placement.
        d=sum(last)-sum(first)
        X=centered(x);Y=centered(y)
        for tag,z in [('raw',[v+sum(y)-sum(x) for v in Y]),('center',Y),('proof',[v+d for v in Y]),('apart',[v+max(X)-min(Y)+1 for v in Y])]:
            disjoint=int(min(z)>max(X) or min(X)>max(z))
            val={}
            for t,k in enumerate(names):
                b=margins(X,z,t,True)[0]
                r=margins(X,z,t,False)[0]
                assert r==margins(x,y,t,False)[0] and dot(z,S[t])==4*dot(y,S[t])
                assert b>=r and (not disjoint or b==r)
                val[k]=b
            H.append(dict(**a,mode=tag,disjoint=disjoint,**val))
    return H
def main():
    H=scan();W=[];Z=[]
    for tag in ['raw','center','proof','apart']:
        V=[r for r in H if r['mode']==tag]
        for (m,),G in list(group(V,'m').items())+[(('all',),V)]:
            for a in axes:
                P=[r for r in G if r['axis']==a]
                W.append(dict(mode=tag,model=m,axis=a,n=len(P),apart=sum(r['disjoint'] for r in P),
                       **{q:sum(r[q] for r in P) for q in names}))
                if m=='all':print(*W[-1].values())
        A=np.array([[[sum(z[t] for z in V if z['axis']==a and z['i']//2==i) for t in names] for a in axes] for i in range(12)])
        B=3*A-A.sum(1,keepdims=True)
        for label,T in [('cube',B),('arms',np.stack([np.roll(B[:,0],-j,axis=1) for j in range(3)],axis=1))]:
            X=dist(T);r=abs(X[0,1]);M=abs(X).max(1)
            Z.append(dict(mode=tag,kind=label,vote=X[0,1],n=len(M),fixed=int((abs(X[:,1])>=r).sum()),search=int((M>=r).sum()),
                maxval=M[0],peak=int((M>=M[0]).sum())))
    emit('centre',W);emit('centrer',Z)
if __name__=='__main__':main()
