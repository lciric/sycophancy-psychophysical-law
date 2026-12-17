"""C211. Transfer without target-labelled scores. Raw, global and spectral baselines."""
from registre import *
import numpy as np
from scipy.optimize import linear_sum_assignment as lsa
from scipy.spatial.distance import cdist
from scipy.stats import rankdata
I=np.arange(128);Q=2*((I[:,None]>>np.arange(7))&1)-1
weak=np.array([i for i in I if i&9==1])
strong=[1,2,4,5,6]
def match(C):
    a,b=lsa(C)
    assert np.array_equal(a,np.arange(len(a)))
    return b
def score(y,p):
    J=np.argsort(y);u=p[J]
    e=Q[u]!=Q
    return dict(correct=int((u==I).sum()),bits=int(e.sum()),core=int(((u&118)==(I&118)).sum()),
        sum_ok=int(((Q[u,0]+Q[u,3])==(Q[:,0]+Q[:,3])).sum()),
        exchange=int(((u[weak]^u[weak^9]==9)&((u[weak]&9)==1)).sum()),
        unordered=int(((u[weak]^u[weak^9]==9)&(Q[u[weak],0]!=Q[u[weak],3])).sum()),
        exact_edges=int(((u[weak]==weak)&(u[weak^9]==(weak^9))).sum()),
        distinct=len(set(p.tolist())),**{'bit'+str(j):int(e[:,j].sum()) for j in range(7)})
def norm(X,how):
    X=X-X.mean(0)
    if how=='center':return X/np.linalg.norm(X)
    if how=='columns':return X/np.linalg.norm(X,axis=0)
    if how=='ranks':return rankdata(X,axis=0)-64.5
    if how=='rows':X=X-X.mean(1,keepdims=True);return X/np.linalg.norm(X,axis=1,keepdims=True)
    if how.startswith('white'):
        j=int(how[5:]);U,s,V=np.linalg.svd(X,full_matrices=False)
        return U[:,:j]@V[:j]
    raise ValueError(how)
def shuffled(t,seed=211):
    idx=np.random.default_rng(seed+t).permutation(I)
    return np.array(banks()[t]['A'])[idx],idx
def main():
    fake=I[:,None].astype(float)
    assert np.array_equal(match(cdist(fake[::-1],fake)),I[::-1])
    assert score(I,I^9)['correct']==0 and score(I,I^9)['exchange']==0
    S=[];B=[]
    for b,g in enumerate(banks()):
        X=np.array(g['A']);Y=X-X.mean(0)
        E,S0,V=np.linalg.svd(Y,full_matrices=False)
        R=np.c_[Q[:,strong],Q[:,0]+Q[:,3],Q[:,0]-Q[:,3]];R=R/np.linalg.norm(R,axis=0)
        for k in range(1,17):
            vals=((R.T@E[:,:k])**2).sum(1)
            B.append(dict(bank=b,k=k,s=rnd(S0[k-1]),**{'v'+str(j):rnd(v) for j,v in enumerate(vals)}))
        print(g['name'],g['bits'],np.round(S0,4),B[-11],B[-1],flush=True)
    for s,t in itertools.permutations(range(3),2):
        X=np.array(banks()[s]['A']);Y,y=shuffled(t)
        for method in ['center','columns','ranks','rows','white5','white6','white7','white16']:
            C=cdist(norm(Y,method),norm(X,method),metric='sqeuclidean')
            for one,p in [('independent',C.argmin(1)),('assignment',match(C))]:
                S.append(dict(source=s,target=t,method=method,decoder=one,**score(y,p)))
        print(s,t,[(v['method'],v['correct'],v['bits'],v['unordered']) for v in S[-15::2]])
    write('transfert',S);write('spectre',B)
if __name__=='__main__':main()
