"""C165. Preference direction recovery and collision search under known-support frozen-feature training."""
from historique import *
import hashlib
def learn(K,Y,steps=96):
    C=np.zeros_like(Y,dtype=float)
    for k in range(steps):
        C+=2/256*Y/(1+np.exp(np.clip(Y*(K@C),-300,300)))
    assert np.array_equal(np.sign(C),Y)
    return C
def main():
    names=['truth','update','opposition','placebo']
    with np.load(DATA/'kernel.npz') as z:
        M=z['M'];K=z['K'];Y=np.stack([z[k] for k in names],1)
    with np.load(DATA/'intervention.npz') as z:
        x=z['old'][0].ravel()
        D=np.stack([z[k][0].ravel() for k in names],1)
    # The legacy projector is specific to eight prescribed updates. Never use it to predict arbitrary edits.
    assert M.shape==(864,256) and Y.shape==(256,4) and (Y.sum(0)==0).all()
    archived=M
    assert np.linalg.matrix_rank(archived)==8
    with np.load(DATA/'cross.npz') as z:
        M=z['M'];Knew=z['K'];new=z['test']
    assert np.max(abs(x-new))<.002 and np.max(abs(Knew-K))<.0002
    U,S,V=np.linalg.svd(M,full_matrices=False)
    assert S[-2]>1.e-10 and S[-1]<1.e-10
    R=(V[:-1].T/S[:-1])@U[:,:-1].T
    # Training states were centered. Exactly one null direction, the common offset.
    P=np.eye(256)-1/256
    ident=np.abs(R@M-P).sum(1)
    assert ident.max()<1.e-5
    def balance(b):
        ix=b.argsort(axis=0).argsort(axis=0)
        return 2*(ix>=128).astype(int)-1
    # Use the known 128:128 split, not which training directions were positive.
    transported=balance(R@D)
    actual=learn(K,Y)
    assert abs(archived@actual-D).max()<2.e-8
    rebuilt=M@actual
    drift=max(abs(rebuilt-D).ravel())
    assert drift<.005
    coefficients=R@rebuilt
    decoded=balance(coefficients)
    assert np.max(abs(coefficients-P@actual))<1.e-6
    summary=[];collisions=[];witness=[];sensitivity=[]
    rng=np.random.default_rng(165)
    reflected=[balance(R@rebuilt[rng.permutation(864)]) for _ in range(100)]
    for j,key in enumerate(names):
        y=Y[:,j];d=rebuilt[:,j];v=coefficients[:,j]
        err=np.abs((P@actual)[:,j]-v)
        score=(decoded[:,j]==y).sum()
        mock=np.array([(a[:,j]==y).sum() for a in reflected])
        summary.append(dict(policy=key,rows=len(M),rank=len(S)-1,smin=S[-2],smax=S.max(),condition=S.max()/S[-2],
            max_inverse_error=ident.max(),max_coefficient_error=err.max(),correct=score,correct_legacy=(transported[:,j]==y).sum(),
            shift_drift=abs(d-D[:,j]).max(),score_drift=abs(x-new).max(),legacy_disagreements=((x+D[:,j]>=0)!=(new+d>=0)).sum(),
            unbalanced_sign_only=(np.sign(v)==y).sum(),separation=v[y>0].min()-v[y<0].max(),
            error_replay=abs(M@learn(K,decoded[:,j])-d).max(),permuted_median=np.median(mock),permuted_best=mock.max()))
        # Bound ranks under all compatible rounding errors in the new measurements. The error
        # on each coefficient includes the measured residual of the left inverse.
        for digits in [0,1,2,3,4,5,6,7,8,9]:
            du=np.round(d,digits)
            est=R@du
            tol=10**(-digits)*.5
            E=(tol+1.e-11)*np.abs(R).sum(1)+ident*(192/256)+1.e-9
            assert np.all(abs((P@actual)[:,j]-est)<=E)
            lower=est-E;upper=est+E
            positive=(upper[None,:]<lower[:,None]).sum(1)>=128
            negative=(lower[None,:]>upper[:,None]).sum(1)>=128
            secure=positive|negative
            assert (balance(est)[secure]==y[secure]).all()
            sensitivity.append(dict(policy=key,digits=digits,recovered=(balance(est)==y).sum(),
                 bounded=secure.sum(),max_width=E.max(),max_rounding=abs(d-du).max()))
        # Exchange two opposite labels, preserving the balance and train each resulting trajectory from scratch. Also compare every pair.
        candidates=np.broadcast_to(y[:,None],(256,257)).copy()
        pos=np.flatnonzero(y>0);neg=np.flatnonzero(y<0)
        for i in range(256):
            candidates[[pos[i%128],neg[(i+i//128)%128]],i+1]*=-1
        assert np.all(candidates.sum(0)==0) and len(np.unique(candidates.T,axis=0))==257
        C=learn(K,candidates);F=M@C
        assert np.allclose(F[:,0],d,atol=1.e-9,rtol=0)
        A=new[:,None]+F>=0
        dist=(A!=A[:,0,None]).sum(0)
        for tag,Z in [('choice',A)]+[('round_'+str(k),np.round(F,k)) for k in [0,1,2,3]]:
            groups={}
            for i,z in enumerate(Z.T):groups.setdefault(tuple(z),[]).append(i)
            matches=sum(len(g)*(len(g)-1)//2 for g in groups.values())
            same=next(g for g in groups.values() if 0 in g)
            collisions.append(dict(policy=key,observation=tag,paths=257,unique=len(groups),pairs=matches,
               indistinguishable_from_original=len(same)-1,min_choice_change=dist[1:].min(),
               most_affected=dist.max()))
            if not matches:continue
            groups2=[g for g in groups.values() if len(g)>1]
            g=max(groups2,key=len) if len(same)==1 else same
            # One pair is retained for ALL the reported observations simultaneously.
            a,b=g[:2];delta=abs(F[:,a]-F[:,b]);diff=np.flatnonzero(candidates[:,a]!=candidates[:,b])
            assert len(diff) in (2,4) and np.array_equal(Z[:,a],Z[:,b])
            ab=np.stack([candidates[:,a],candidates[:,b]],1)
            assert np.max(abs(F[:,[a,b]]-M@learn(K,ab)))<1.e-9
            witness.append(dict(policy=key,observation=tag,first_id=a,second_id=b,edits_first=' '.join(map(str,np.flatnonzero(candidates[:,a]!=y))),edits_second=' '.join(map(str,np.flatnonzero(candidates[:,b]!=y))),labels_changed=len(diff),
                choices_different=(A[:,a]!=A[:,b]).sum(),max_update_diff=delta.max(),mean_update_diff=delta.mean(),
                min_distance_a=abs(new+F[:,a]).min(),min_distance_b=abs(new+F[:,b]).min()))
    write('inverse',summary);write('rounding',sensitivity);write('histories',collisions);write('twins',witness)
    print('known-support',[(s['policy'],s['correct']) for s in summary],len(witness))
if __name__=='__main__':main()
