"""C201. Fixed-cost plane selection with grouped row permutations and no test-universe tuning."""
from lecture import *

def main():
    H=np.array([matrices(m,l)[0] for m,l in itertools.product(MODELS,LANG)]).reshape(5,2,24,8)
    q=np.arange(240).reshape(5,2,24)
    F=[]
    for j in range(6):F.append(('names',str(j),q[:,:,4*j:4*j+4].ravel()))
    for i,m in enumerate(MODELS):F.append(('model',m,q[i].ravel()))
    F+=[('family','tulu',q[:4].ravel()),('family','qwen',q[4].ravel())]
    rng=np.random.default_rng(20113)
    # Same reordering in all five versions for a given parcel, language and coding.
    perm=np.concatenate([np.broadcast_to(np.arange(8),(1,2,24,8)),rng.random((999,2,24,8)).argsort(axis=-1)],axis=0)
    X=np.take_along_axis(H[None],perm[:,None],axis=-1).reshape(1000,240,8)
    C=np.stack([(decode(X,S)==Y).sum(axis=-1) for S in planes],axis=-1)
    assert np.all(C[0,:,4]==8)
    R=[];W=defaultdict(list)
    for case,z,I in F:
        Te=C[:,I,:].sum(axis=1)
        Tr=C.sum(axis=1)-Te
        fit=Tr.argmax(axis=1)
        scores=Te[np.arange(len(Te)),fit]
        winners=Tr[0]==Tr[0].max();other=Te[0][winners]
        R.append(dict(split=case,held=z,train=8*(240-len(I)),test=8*len(I),chosen=fit[0]+1,
            all_winners=' '.join(map(str,np.flatnonzero(winners)+1)),hits=scores[0],low=other.min(),high=other.max(),
            mean=fmt(scores[1:].mean()),max_null=scores[1:].max(),ge=int((scores[1:]>=scores[0]).sum())))
        W[case].append(scores)
    Z=[]
    for case,L in W.items():
        v=sum(L)
        Z.append(dict(split=case,folds=len(L),total=1920,hits=v[0],mean_shuffle=fmt(v[1:].mean()),max_shuffle=v[1:].max(),
                       ge=int((v[1:]>=v[0]).sum())))
    write('choix_plans',R);write('choix_bilan',Z)
    for r in Z:print(*r.values())
if __name__=='__main__':main()
