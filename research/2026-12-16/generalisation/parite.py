"""C173. Full-factorial Walsh audit. Exhaustive balanced twofold diagnostics, not a new experiment."""
from full import *
def design(y):
    # Column j is the character indexed by bits set in integer j.
    return np.prod(np.where(Z[None,:,:]<0,y[:,None,:],1),axis=2)
def stats(y,u,train,degree,decoder='all'):
    A=design(y)[:,degree]
    test=~train
    coef=np.linalg.lstsq(A[train],u[train],rcond=1e-12)[0]
    fitted=A@coef
    if decoder=='all':z=y[nearest(u[test],fitted)]
    else:z=y[test][nearest(u[test],fitted[test])]
    return np.array([sum(np.all(z==y[test],axis=1)),(z==y[test]).mean(),
                       abs(u[test]-fitted[test]).mean()/abs(u[test]-u[train].mean(0)).mean()])
def main():
    q=[];eff=[]
    deg=np.array([i.bit_count() for i in range(128)])
    for name in ['pythia','smol']:
        for opt,y,x,v,t,meta in load(name):
            order=np.argsort(code(y));u=v[order];y=y[order]
            assert np.array_equal(y,Z)
            A=design(y)
            assert np.array_equal(A.T@A,128*np.eye(128))
            w=A.T@u/128
            assert np.max(abs(A@w-u))<1e-10
            for key,mat in [('raw',u),('within',u-u.mean(1,keepdims=True))]:
                beta=A.T@mat/128
                var=np.square(beta).sum(1)
                power=np.bincount(deg,var);power/=power[1:].sum()
                sv=np.linalg.svd(mat-mat.mean(0),compute_uv=False)
                q.append(dict(name=name,opt=opt,scope=key,pc1=sv[0]**2/(sv@sv),
                    main=power[1],second=power[2],higher=power[3:].sum(),fourup=power[4:].sum()))
            folds=y.prod(1)>0
            # Alias identity. On either training half a character of degree >=4 equals (+/-) its complement.
            # Hence total squared estimation error on the other half is exactly 4 times high-degree energy.
            rng=np.random.default_rng(173)
            partitions=[rng.permutation(folds) for j in range(50)]
            for d in [1,2,3]:
                for method,plans in [('parity',[folds]),('random',partitions)]:
                    a=[]
                    for train in plans:
                        r=[]
                        for f in [train,~train]:
                            D=deg<=d
                            stats1=stats(y,u,f,D)
                            stats2=stats(y,u,f,D,'unseen')
                            r.append(np.r_[stats1,stats2[0]])
                            if method=='parity' and d==3:
                                residual=(A[~f][:,D]@(A[f][:,D].T@u[f]/64))-u[~f]
                                assert np.allclose((residual**2).sum()/64,4*(w[~D]**2).sum(),atol=1.e-10)
                        a.append(np.array(r).sum(0)/[1,2,2,1])
                    z=np.array(a)
                    eff.append(dict(name=name,opt=opt,method=method,degree=d,exact=z[:,0].mean(),bits=z[:,1].mean(),ratio=z[:,2].mean(),
                         exact_testonly=z[:,3].mean(),p95=np.quantile(z[:,0],.95)))
            # Full fitting on scrambled calibration. Retest selection over degrees, not the best degree fixed.
            ctrl=[]
            for _ in range(100):
                v0=u.copy()
                for f in [folds,~folds]:v0[f]=rng.permutation(u[f])
                ctrl.append(max(sum(stats(y,v0,f,deg<=d)[0] for f in [folds,~folds]) for d in [1,2,3]))
            for row in eff[-6:]:
                row['max_null']=max(ctrl)
    write('walsh',q);write('parite',eff)
    for r in eff:
        if r['method']=='parity':print(r['name'],r['opt'],r['degree'],r['exact'],round(r['bits'],3))
if __name__=='__main__':main()
