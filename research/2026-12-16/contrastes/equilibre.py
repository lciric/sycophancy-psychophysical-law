"""C200. All centered orthogonal Walsh half-cubes. Training labels are permuted and refit as a null."""
from ordinal import *
from scipy.spatial.distance import cdist

def whiten(R):
    U,s,V=np.linalg.svd(R,full_matrices=False)
    assert min(s)>1.e-10
    return V.T/s

def readers(A,Z,B,options):
    center=A.mean(axis=0)
    X=A-center;T=B-center
    W=np.linalg.lstsq(X,Z,rcond=None)[0]
    Y=T@W;E=Z-X@W
    V=whiten(E)
    costs=cdist(Y@V,options@V,'sqeuclidean')
    # Opposite direction. The difference between the two costs must be constant in the candidate.
    H=Z.T@X/len(Z)
    F=X-Z@H
    J=whiten(F)
    f=cdist(T@J,(options@H)@J,'sqeuclidean')
    arg=costs.argmin(axis=1)
    assert np.array_equal(arg,f.argmin(axis=1))
    deviation=np.max(np.ptp(costs-f,axis=1)/np.maximum(1,costs.max(axis=1)))
    assert deviation<1.e-6
    # Greedy residual correction, computed from the inverse residual covariance.
    direct,seq,order=predict(A,Z,B)
    R=E.T@E
    assert np.array_equal(direct,sign(Y))
    h=[];p=np.zeros_like(seq)
    for i in order:
        j=int(i);u=Y[:,j].copy()
        if h:u+=(p[:,h]-Y[:,h])@np.linalg.solve(R[np.ix_(h,h)],R[h,j])
        p[:,j]=sign(u);h.append(j)
    assert np.array_equal(seq,p)
    second=np.partition(costs,1,axis=1)[:,:2]
    tied=second[:,1]-second[:,0]<=1.e-10
    z=options[arg].copy();z[tied]=0
    return direct,seq,z,order,deviation,int(tied.sum())

def main(out):
    data=[]
    for key,Y,X,T,P,D in banks():
        for mask in range(1,128):
            J=[j for j in bits if mask>>j&1]
            if len(J)<3:continue
            base=Y[:,J].prod(axis=1)
            for fold in (0,1):
                ix=np.flatnonzero(base==(1 if not fold else -1));test=np.flatnonzero(base!=base[ix[0]])
                assert len(ix)==64 and len(test)==64 and (Y[ix].sum(axis=0)==0).all()
                assert np.array_equal(Y[ix].T@Y[ix],64*np.eye(7))
                A=X[ix];B=X[test];F=Y[test]
                U,V=adjust(A,B,'column','uniform')
                rng=np.random.default_rng([2001,mask,fold])
                perm=rng.permutation(64) if mask!=127 else np.random.default_rng(19961+fold).permutation(64)
                for labels,Z in [('actual',Y[ix]),('null',Y[ix][perm])]:
                    direct,s,q,order,err,tie=readers(A,Z,B,cube(7))
                    r,a,_=predict(U,Z,V)
                    def hits(z):return int(np.all(z==F,axis=1).sum())
                    data.append(dict(**key,mask=mask,size=len(J),fold=fold,labels=labels,order=order,
                          direct=hits(direct),successive=hits(s),joint=hits(q),rank_direct=hits(r),rank_successive=hits(a),
                          disagreement=int(np.any(s!=q,axis=1).sum()),tie=tie,error=err))
        print(*key.values(),'done',len(data),flush=True)
        write('equilibre',data,out)
    assert len(data)==3*99*2*2
if __name__=='__main__':run(main,['equilibre'])
