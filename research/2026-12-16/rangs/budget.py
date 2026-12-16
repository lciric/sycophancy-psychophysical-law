"""C199. Minimum training questions needed for seven exact affine thresholds among at most 16 of 23 measurements."""
from lecture import *
from itertools import combinations
def main(out):
    trials=[]
    for c in read('smol')['cases']:
        if not (c['n']==7 and c['mode']=='adam'):continue
        Y=np.array([p['sign'] for p in c['paths']])
        X=np.array([p['test']['m'] for p in c['paths']])
        T=np.array([p['train']['m'] for p in c['paths']])
        results=[]
        for k in range(1,8):
            success=[];feasible=[]
            for jj in combinations(range(7),k):
                for v in ['upper','fixed']:
                    N=16 if v=='upper' else 16-k
                    U=np.c_[X[:,:N],T[:,list(jj)]]
                    ok=True
                    for j in (0,3,1,2,4,5,6):
                        z,a,p=solve_sign(U,Y[:,j])
                        assert z!='open'
                        trials.append(dict(k=k,subset='-'.join(map(str,jj)),kind=v,prefix=N,bit=j,status=z,
                                support=' '.join(map(str,p)),integers=' '.join(map(str,a))))
                        if z!='separator':ok=False;break
                    if ok:
                        if v=='fixed':success.append(jj)
                        else:feasible.append(jj)
                    if not ok and v=='upper':break
            results.append((k,len(feasible),len(success)))
            print(k,'potential',len(feasible),'attained',len(success),success[:4],flush=True)
            if success:break
        assert success and all(x[1]==0 for x in results[:-1]),results
    write('budget',trials,out)
if __name__=='__main__':replay199(main,['budget'])
