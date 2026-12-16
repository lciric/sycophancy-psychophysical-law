"""C137: recover signed support up to centering. Use only score changes, queried cross-kernel and explicit prior."""
from replay import *
def decide(z,bound):
    res=np.full(256,9)
    res[abs(z)+bound<1/256]=0
    res[z-bound>0]=1;res[z+bound<0]=-1
    return res
def scenarios(u,er,count,anchor=None):
    if count==0:
        # Balanced training and no omissions: first 128 sorted entries must be negative.
        order=np.argsort(u)
        uncertain=2*er
        low=u[order[127]];high=u[order[128]]
        y=np.full(256,9)
        y[(u+uncertain<high)]=-1;y[(u-uncertain>low)]=1
        yield 'balanced',y,0
        return
    if anchor is not None:
        yield 'one_known_zero',decide(u-u[anchor],2*er),1
    # In any feasible solution, 64 estimated entries lie within er of the same shift.
    s=np.sort(u)
    eligible=np.where(s[count-1:]-s[:257-count]<=2*er)[0]
    assert len(eligible)
    possibilities=[]
    for j in eligible:
        a,b=s[j+count-1]-er,s[j]+er
        z=u-(b+a)/2
        possibilities.append(decide(z,er+(b-a)/2))
    E=np.stack(possibilities)
    yield 'count_only',np.where((E==E[0]).all(0),E[0],9),len(eligible)
def run():
    data=np.load(root/'mesures'/'double.npz',allow_pickle=False)
    Z=data['Z'];K=data['K'];D=data['d']
    names,H,mixed=fit(K)
    print('primal null',np.abs(D[-2:]).max())
    assert np.abs(D[-2:]).max()<1e-10
    u,s,vt=np.linalg.svd(Z,full_matrices=False)
    assert s[-1]<1e-10 and s[-2]>1e-8
    R=(vt[:-1].T/s[:-1])@u[:,:-1].T
    P=np.eye(256)-1/256
    defect=np.sum(abs(R@Z-P),axis=1).max()
    norm=np.sum(abs(R),axis=1).max()
    rows=[]
    for i,(tag,target) in enumerate([('mixed',mixed),('cut',agree*(~bad)),('agree',agree)]):
        a=H[-1,:,names.index(tag)]
        assert np.all(np.sign(a)==target)
        error=np.max(abs(D[i]-Z@a))
        # Conditional checks of finite-precision consistency against the primal replay.
        assert error<1e-11
        for places in [None,8,7,6,5,4,3,2]:
            q=0 if places is None else 10.**(-places)
            v=D[i] if q==0 else D[i].round(places)
            z=R@v
            bound=(1e-11+.5*q)*norm+.75*defect+1e-9
            assert np.max(abs(z-P@a))<bound
            missing=np.where(target==0)[0]
            for code,y,options in scenarios(z,bound,len(missing),int(missing[0]) if len(missing) else None):
                pre=int((y!=9).sum())
                if code=="count_only" and (abs(y)==1).sum()==256-len(missing):
                    y[y==9]=0
                ok=y!=9
                assert (y[ok]==target[ok]).all()
                rows.append(dict(policy=tag,prior=code,decimals='full' if not q else places,before_count=pre,recognized=int(ok.sum()),
                    zeros=int((y==0).sum()),windows=options,max_error_bound=bound,smallest=s[-1],next_sv=s[-2],
                    true_error=np.max(abs(z-P@a)),primal_error=error,uniform_path=np.abs(D[-2:]).max()))
    table('centered',rows)
if __name__=='__main__':run()
