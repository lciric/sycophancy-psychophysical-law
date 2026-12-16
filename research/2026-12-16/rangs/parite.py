"""C199. Labelled half cube used for calibration. Held-out histories, no target distribution supplied until optional assignment."""
from questions import *

def fit(X,Y,T):
    # OLS, rank-7 OLS and fixed ridge with quadratic interactions of the leading eight scores.
    mean=X.mean(axis=0)
    U,s,V=np.linalg.svd(X-mean,full_matrices=False)
    assert min(s)>1.e-10
    R=(T-mean)@V.T/s
    a=Y.mean(axis=0);W=Y-a
    for tag,n in [('linear',len(s)),('rank7',7)]:
        yield tag,a+R[:,:n]@(U[:,:n].T@W)
    i,j=np.triu_indices(min(8,len(s)))
    def build(F):
        return np.c_[F,(F[:,i]*F[:,j])*np.sqrt(len(X))]
    A,B=build(U),build(R)
    b=A.mean(axis=0);C=A-b
    yield 'quadratic',a+(B-b)@np.linalg.solve(C.T@C+.1*np.eye(C.shape[1]),C.T@W)

def main(out):
    rows=[];details=[]
    for m in ['smol','pythia']:
        for c in read(m)['cases']:
            if c['n']!=7:continue
            Y=np.array([p['sign'] for p in c['paths']])
            X=np.array([p['test']['m'] for p in c['paths']])
            T=np.array([p['train']['m'] for p in c['paths']])
            assert np.array_equal(Y,cube(7))
            for split in ('parity','random'):
                train=np.prod(Y,axis=1)==1 if split=='parity' else np.random.default_rng(19913).permutation(128)<64
                if split=='parity':
                    for mask in range(1,127):
                        h=np.prod(Y[:,[i for i in range(7) if mask>>i&1]],axis=1)
                        assert not sum(h[train]) and not sum(h[~train])
                for name,M in [('external16',X),('external7',X[:,:7]),('train7',T),('mix16',np.c_[X[:,:9],T])]:
                    for flip in (0,1):
                        ix=np.flatnonzero(train if flip==0 else ~train)
                        test=np.flatnonzero(~train if flip==0 else train)
                        Z=Y[ix]
                        order=np.random.default_rng(19991+flip).permutation(len(test))
                        options=Y[test][order]
                        for item,F in [('actual',Z),('null',Z[np.random.default_rng(19961+flip).permutation(len(Z))])]:
                            for kind,estimate in fit(M[ix],F,M[test]):
                                y=Y[test]
                                # Exact ties abstain, counting against all-or-nothing success.
                                guess=np.sign(estimate)
                                missing=(guess==0).any(axis=1)
                                ok=(guess==y)
                                cost=distances(estimate,options)
                                matches=options[linear_sum_assignment(cost)[1]]
                                key=dict(model=m,mode=c['mode'],split=split,readout=name,fold=flip,labels=item,method=kind)
                                rows.append(dict(**key,n=len(y),ties=int(missing.sum()),whole=int(ok.all(axis=1).sum()),
                                        bits=int(ok.sum()),constrained=int((matches==y).all(axis=1).sum()),
                                        **{'bad'+str(k):int((~ok[:,k]).sum()) for k in range(7)}))
                                if split=='parity' and name in ('external16','mix16') and item=='actual' and kind=='linear':
                                    def codes(z):return (((1-z)//2)@(1<<np.arange(7))).astype(int)
                                    for i,n,k,u in zip(test,codes(guess),codes(matches),missing):
                                        details.append(dict(**key,history=i,predicted=n if not u else -1,allocated=k))
    write('parite',rows,out);write('predictions',details,out)
    for r in rows:
        if r['labels']=='actual' and r['split']=='parity' and r['method']=='linear':
            print(r['model'],r['mode'],r['readout'],r['fold'],r['whole'],r['constrained'])
if __name__=='__main__':replay199(main,['parite','predictions'])
