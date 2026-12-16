"""C167. No class-count prior. Sign invariance reduces exact matching to 257 cuts, including both constants."""
from inverse import *
def ordered(r):
    # Column k proposes k positive labels. Ties within a class do not matter.
    rank=(-r).argsort(kind='stable').argsort()
    return np.where(rank[:,None]<np.arange(257),1,-1)
def main():
    names=['truth','update','opposition','placebo']
    with np.load(DATA/'kernel.npz') as z:
        K=z['K'];Y=np.stack([z[k] for k in names],1)
    with np.load(DATA/'cross.npz') as z:M=z['M']
    with np.load(DATA/'intervention.npz') as z:prior=np.stack([z[k][0].ravel() for k in names],1)
    U,S,V=np.linalg.svd(M,full_matrices=False)
    assert S[-1]<1.e-10<S[-2]
    R=(V[:-1].T/S[:-1])@U[:,:-1].T
    P=np.eye(256)-1/256
    residual=abs(R@M-P).sum(1)
    extra=np.random.default_rng(167).permutation(256)
    targets=np.hstack([Y,np.stack([np.where(extra<n,1,-1) for n in [0,1,7,43,86,127,167,241,255,256]],1)])
    D=M@learn(K,targets)
    results=[];bounds=[];path=[]
    assert abs(D[:,-1]-D[:,4]).max()<1.e-9
    for j,key in enumerate(names+['stress_'+str(t) for t in range(10)]):
        d=D[:,j];actual=targets[:,j]
        # Neither known training labels nor the number of plus signs enter the inversion.
        p=R@d;proposals=ordered(p)
        weights=learn(K,proposals)
        predicted=M@weights
        gaps=abs(predicted-d[:,None]).max(0)
        candidates=np.flatnonzero(gaps<1.e-8)
        best=gaps.argmin()
        assert len(candidates)>=1 and np.any((proposals[:,candidates]==actual[:,None]).all(0))
        assert np.all((weights*proposals)>=1/256-1.e-12)
        solved=proposals[:,best]
        other=np.flatnonzero(gaps>=1.e-8)
        row=dict(policy=key,true_positive_count=(actual>0).sum(),selected_count=best,
            possible=' '.join(map(str,candidates)),matches=len(candidates),error=gaps[best],second_gap=np.partition(gaps,1)[1],
            next_distinct=gaps[other].min(),correct_if_unique=(solved==actual).sum() if len(candidates)==1 else '',
            legacy_correct='',legacy_gap='',legacy_runner_up='')
        if j<4:
            old=ordered(R@prior[:,j]);err=abs(M@learn(K,old)-prior[:,j,None]).max(0)
            row.update(legacy_correct=(old[:,err.argmin()]==actual).sum(),legacy_gap=err.min(),legacy_runner_up=np.partition(err,1)[1])
            for i,g in enumerate(gaps):path.append(dict(policy=key,proposed_count=i,max_error=g))
            for digits in [3,4,5,6,7,8]:
                d0=np.round(d,digits);tol=.5*10**(-digits)
                E=(tol+1.e-11)*abs(R).sum(1)+.75*residual+1.e-9
                # If max(E) < 1/256 then even the smallest opposite-signed pair cannot have its order reversed.
                safe=bool(E.max()<1/256)
                alt=ordered(R@d0)
                all_pred=M@learn(K,alt)
                fit=abs(all_pred-d0[:,None]).max(0)
                count=(fit<=tol+1.e-10).sum()
                if safe:assert count>=1 and np.any((alt[:,fit<=tol+1.e-10]==actual[:,None]).all(0))
                bounds.append(dict(policy=key,digits=digits,max_uncertainty=E.max(),order_certified=int(safe),fits=count,
                   unique_under_rounding=int(safe and count==1),best_match=(alt[:,fit.argmin()]==actual).sum(),
                   second_gap=np.partition(fit,1)[1]))
        results.append(row)
    write('no_prior',results);write('round_order',bounds);write('cuts',path)
    print('number of feasible label sets', [o['matches'] for o in results])
if __name__=='__main__':main()
