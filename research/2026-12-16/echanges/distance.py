"""Sharp distance to differences of global scores. Cycle witnesses and matching vertex potentials."""
from triangles import *
def optimum(v,C):
    n=7
    A=[[0]*n for _ in range(n)]
    for (i,j),x in zip(C,v,strict=True):A[i][j],A[j][i]=int(x),-int(x)
    best=Q(0);path=[0,1]
    # Enumerate maximal paths to each endpoint by length.
    for i in range(n):
        S=[(A[i][j],(i,j)) for j in range(n)]
        for t in range(2,n+1):
            S=[max((a+A[k][j],p+(j,)) for k,(a,p) in enumerate(S)) for j in range(n)]
            w,b=S[i]
            if Q(w,t)>best or (Q(w,t)==best and t<len(path)):
                best=Q(w,t);path=b[:-1]
    assert len(set(path))==len(path)
    assert Q(sum(A[i][j] for i,j in zip(path,path[1:]+path[:1])),len(path))==best
    q=best.denominator;b=best.numerator
    p=[0]*n
    for _ in range(n-1):
        p=[max(p[i],max(p[j]+q*A[i][j]-b for j in range(n))) for i in range(n)]
    assert max(abs(p[i]-p[j]-q*A[i][j]) for i,j in C)==b
    return best,path,p
def main():
    C,H,W,P,F,Z,T,ix=setup()
    R=[];L=[]
    U=((np.arange(128)[:,None]>>np.arange(7))&1)*2-1
    B=np.column_stack([np.ones(128,dtype=int),U])
    assert np.array_equal(B.T@B,128*np.eye(8))
    for k,c,ids in levels():
        M,d,u,wrong=records(c,ids)
        proj=B@(B.T@M)
        A=values(proj,W)
        assert np.all(A==A[:,0:1])
        for chan,Y in list(gate(M,u))+[('threshold',(proj>0).astype(int))]:
            J=values(Y,W)
            totals=[J[:,:,wrong].sum(-1),J.sum(-1)]
            for q in range(16):
                V=edges(J[:,:,q],Z,ix)
                s=strength(V)
                if chan=='threshold':assert s.max()<=0
            for tag,G,m in zip(('wrong','all'),totals,(8,16)):
                V=edges(G,Z,ix)
                score0=strength(V)
                im,jm=map(int,np.unravel_index(score0.argmax(),score0.shape))
                den=UNIT*m*(d if chan=='margin' else 1)
                L.append(dict(model=k,channel=chan,advice=tag,groups_any=int((score0>0).any(1).sum()),
                    groups_incoherent=int((V.sum(-1)!=0).any(1).sum()),n_triangles=int((score0>0).sum()),
                    changes=int(((M>0)!=(proj>0)).sum()),ties=int((proj==0).sum()),den=den,best=int(score0.max())))
                for method,g in [('type',F),('searched',im),('fine',0),('coarse',len(P)-1)]:
                    a=G[np.arange(len(C)),Z[:,g]]
                    rho,path,p=optimum(a,C)
                    R.append(dict(model=k,channel=chan,advice=tag,method=method,partition=label(P[g]),
                       den=den,radius=str(rho/den),cycle=code(path),pot_den=den*rho.denominator,pot=' '.join(map(str,p)),
                       coarse_cost=fmt(max(abs(a-G[:,-1]))/den),fine_cost=fmt(max(abs(a-G[:,0]))/den),
                       max_triangle=int(score0[g].max()),n_positive=int((score0[g]>0).sum())))
            print(k,chan,L[-2]['groups_any'],L[-2]['groups_incoherent'],L[-2]['changes'])
    write('distance',R);write('seuil',L)
if __name__=='__main__':main()
