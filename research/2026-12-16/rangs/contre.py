"""C199. Post hoc forward prediction followed by three decision rules."""
from prix import *
import itertools
def basis(Y,d):
    return np.column_stack([np.ones(len(Y))]+[Y[:,v].prod(axis=1) for k in range(1,d+1) for v in itertools.combinations(range(7),k)])
def model(X,F,Y,d):
    A=X-X.mean(axis=0)
    H=basis(F,d)
    M,_,rank,s=np.linalg.lstsq(H,A,rcond=None)
    if rank<len(M):return
    E=A-H@M
    for name,G in [('euclidean',np.eye(A.shape[1])),('whiten',A),('residual',E)]:
        if name=='residual' and len(E)-rank<16:continue
        u,s,V=np.linalg.svd(G,full_matrices=False)
        assert s.min()>1.e-12
        W=V.T/s
        yield name,W,basis(Y,d)@M,s.max()/s.min()
def main(out):
    rows=[]
    with (ROOT199/'prix.csv').open(encoding='utf8') as fp:
        ref={(r['model'],r['mode'],r['split'],int(r['fold']),r['labels'],r['method']):(int(r['no_list']),int(r['listed'])) for r in csv.DictReader(fp)}
    for key,X,Y in grids_read():
        ids=np.arange(128)
        for split in ('parity','random'):
            train=Y.prod(axis=1)==1 if split=='parity' else np.random.default_rng(19913).permutation(128)<64
            for flip in (0,1):
                ix=ids[train if flip==0 else ~train];test_ids=ids[~train if flip==0 else train]
                for label,F in [('actual',Y[ix]),('null',Y[ix][np.random.default_rng(19961+flip).permutation(64)])]:
                    for d in (1,2,3):
                        H=basis(F,d)
                        if split=='parity':assert np.array_equal(H.T@H,64*np.eye(H.shape[1]))
                        k=dict(**key,split=split,fold=flip,labels=label,degree=d,rank=np.linalg.matrix_rank(H))
                        if k['rank']<H.shape[1]:
                            rows.append(dict(**k,method='rank_deficient',no_list='',listed='',assigned='',gap='',listed_gap='',ties='',condition=''))
                            continue
                        for method,W,P,v in model(X[ix],F,Y,d):
                            S=-cdist((X[test_ids]-X[ix].mean(axis=0))@W,P@W,'sqeuclidean')
                            a,g,t=wins(S,test_ids,ids)
                            u,j,q=wins(S,test_ids,test_ids)
                            listed=test_ids[np.random.default_rng(19991+flip).permutation(64)]
                            order=linear_sum_assignment(-S[:,listed])[1]
                            assigned=int(np.sum(listed[order]==test_ids))
                            if d==1:assert (a,u)==ref[key['model'],key['mode'],split,flip,label,method]
                            rows.append(dict(**k,method=method,no_list=a,listed=u,assigned=assigned,gap=g,listed_gap=j,ties=t,condition=v))
    write('contre',rows,out)
    for r in rows:
        if r['labels']=='actual' and r['split']=='parity' and r['method'] in ('residual','whiten'):
            print(r['model'],r['mode'],r['fold'],r['degree'],r['method'],r['no_list'],r['listed'],r['assigned'])
if __name__=='__main__':replay199(main,['contre'])
