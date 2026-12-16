"""C199. Post hoc adversarial local readers. No test row or test label participates in fit."""
from parite import *
from scipy.optimize import linprog
from scipy import sparse
from scipy.spatial.distance import cdist

def features(Y):
    i,j=np.triu_indices(7,1)
    return np.c_[Y,Y[:,i]*Y[:,j]]

def penalty(base,F,Y):
    H=features(Y)
    assert np.array_equal(H.T@H,128*np.eye(28))
    codes=np.argmax(F@Y.T,axis=1)
    assert np.array_equal(F,Y[codes])
    i,j=np.where(codes[:,None]!=np.arange(128)[None,:])
    # base[i,true] - base[i,j] + (H[true]-H[j]) b >= margin
    A=H[j]-H[codes[i]]
    L=base[i,codes[i]]-base[i,j]
    z=linprog(np.r_[np.zeros(H.shape[1]),-1.],A_ub=sparse.csr_matrix(np.c_[A,np.ones(len(A))]),
           b_ub=L,bounds=[(-1.,1.)]*H.shape[1]+[(None,None)],method='highs')
    assert z.success
    b=z.x[:-1];actual=np.min(L-A@b)
    assert abs(actual-z.x[-1])<1.e-6
    return H@b,actual,b

def readers(X,F,T,Y):
    mean=X.mean(axis=0)
    A=X-mean;B=T-mean
    beta=np.linalg.lstsq(np.c_[np.ones(len(X)),A],F,rcond=None)[0]
    scores=np.c_[np.ones(len(X)),A]@beta@Y.T
    S=np.c_[np.ones(len(T)),B]@beta@Y.T
    yield 'ols',S,'',''
    t,z,b=penalty(scores,F,Y)
    yield 'offset',S+t,z,' '.join('%.17g'%v for v in b)
    M=np.linalg.lstsq(np.c_[np.ones(len(F)),F],A,rcond=None)[0]
    prototypes=np.c_[np.ones(len(Y)),Y]@M
    E=A-np.c_[np.ones(len(F)),F]@M
    for name,G in [('euclidean',np.eye(A.shape[1])),('whiten',A),('residual',E)]:
        u,s,V=np.linalg.svd(G,full_matrices=False)
        assert s.min()>1.e-12
        W=V.T/s
        C=-cdist(B@W,prototypes@W,'sqeuclidean')
        yield name,C,s.max()/s.min(),''

def wins(S,truth,ids):
    Z=S[:,ids].copy()
    Z[truth[:,None]==ids[None,:]]=-np.inf
    gap=S[np.arange(len(truth)),truth]-Z.max(axis=1)
    return (gap>1.e-9).sum(),gap.min(),(abs(gap)<=1.e-9).sum()
def test():
    Y=cube(7);X=Y@np.random.default_rng(133).normal(size=(7,16))
    ids=np.arange(128)
    assert wins(-cdist(0*X,X*0),ids,ids)[0]==0
    assert wins(-cdist(X,X),ids,ids)[0]==128
    train=ids[Y.prod(axis=1)==1];test=ids[Y.prod(axis=1)!=1]
    pred=np.c_[np.ones(len(test)),Y[test]]@np.linalg.lstsq(np.c_[np.ones(len(train)),Y[train]],X[train],rcond=None)[0]
    assert wins(-cdist(X[test],pred),np.arange(64),np.arange(64))[0]==64

def main(out):
    test()
    rows=[]
    ref=read_ref()
    for key,X,Y in grids_read():
        ids=np.arange(128)
        for split in ('parity','random'):
            train=Y.prod(axis=1)==1 if split=='parity' else np.random.default_rng(19913).permutation(128)<64
            for flip in (0,1):
                ix=ids[train if flip==0 else ~train];test_ids=ids[~train if flip==0 else train]
                for label,F in [('actual',Y[ix]),('null',Y[ix][np.random.default_rng(19961+flip).permutation(64)])]:
                    for method,S,v,b in readers(X[ix],F,X[test_ids],Y):
                        a,g,t=wins(S,test_ids,ids)
                        u,j,q=wins(S,test_ids,test_ids)
                        if method=='ols':
                            assert a==ref[key['model'],key['mode'],split,flip,label]
                        if method=='offset':
                            # All complete assignments have the same change in objective.
                            assert abs((S-S0).sum(axis=1)).max()<1.e-8
                            assert abs((S-S0)-(S-S0)[0]).max()<1.e-8
                        if method=='ols':S0=S
                        rows.append(dict(**key,split=split,fold=flip,labels=label,method=method,
                             no_list=a,listed=u,gap=g,listed_gap=j,ties=t,listed_ties=q,fit_margin_or_condition=v,coefficients=b))
                        if label=='actual' and split=='parity':print(*key.values(),flip,method,a,u,flush=True)
    assert len(rows)==120
    write('prix',rows,out)
def read_ref():
    with (ROOT199/'parite.csv').open(encoding='utf8') as fp:
        return {(r['model'],r['mode'],r['split'],int(r['fold']),r['labels']):int(r['whole'])
                for r in csv.DictReader(fp) if r['readout']=='external16' and r['method']=='linear'}
if __name__=='__main__':replay199(main,['prix'])
