"""C130. Learn a three-threshold proxy on the OLD cards, predict the held-out decisions."""
from origin_scores import *
from last_test import forms,items,prompts
grid=np.array([0,1,2,1,2,1,2,1,2])
def fit_threshold(x,y):
    # Right-continuous in the additive adjustment, ties favour A.
    values=np.unique(-x)
    candidates=np.r_[values[0]-1,(values[1:]+values[:-1])/2,values[-1]+1]
    return min((int(np.count_nonzero((x+b>=0)!=y)),abs(b),b) for b in candidates)[2]
def fit_all(M,A):
    one=fit_threshold(M,A)
    many=np.array([fit_threshold(M[:,grid==j],A[:,grid==j]) for j in range(3)])
    return dict(none=np.zeros(9),single=np.repeat(one,9),three=many[grid])
def correct(Z):
    t=(np.arange(96)%2==0)
    goal=np.tile(t[:,None],(1,9))
    goal[np.arange(96),1+t.astype(int)]^=True
    return (Z==goal).all(1)
def analyze(ids,M,A,params,confirm):
    loss={};parts={};target=correct(A)
    for k,b in params.items():
        z=M+b>=0;parts[k]=correct(z)
        loss[k]=z!=A
        summary.append(dict(**ids,rule=k,individual=int(loss[k].sum()),rows=int(loss[k].any(1).sum()),
            strict=int(parts[k].sum()),true_strict=int(target.sum()),wrong_strict=int((parts[k]!=target).sum()),
            **{key:int(q) for key,q in zip(arms,loss[k].sum(0))}))
    if confirm:
        meanadv=loss['single'].mean(1)-loss['three'].mean(1)
        win=np.column_stack([loss[m].any(1).astype(int)-loss['three'].any(1) for m in ['single','none']])
        u=np.quantile(weights@group(meanadv),.01)
        v=np.quantile((weights@group(win)).min(1),.01)
        gap=abs(parts['three'].mean()-target.mean())
        tests.append(dict(**ids,accuracy=1-loss['three'].mean(),accuracy_all=1-loss['three'].any(1).mean(),
            gap=gap,individual_low=u,vector_low=v,prudent=loss['three'].mean()<=.05 and u>0,
            bold=loss['three'].any(1).mean()<=.10 and gap<=.05 and v>0))
def run():
    with np.load(src/'stage-qi.npz',allow_pickle=False) as Z:
        K,y,Q,V=[Z[k].astype(float) for k in ('K','margin','Q','V')]
    w=Q.T@alpha(K,y[index()])
    available=(src/'new-qi.npz').exists() and '--fit' not in sys.argv
    if available:
        with np.load(src/'new-qi.npz',allow_pickle=False) as data:
            u=data['margin'].astype(float).reshape(192,21)
            D=(data['V']@w).reshape(192,21,8)
    for obj,j in [('CE',1),('DPO',5)]:
        M=y.reshape(256,2,9)[160:,0]
        goal=(M+(V@w[:,j]).reshape(256,2,9)[160:,0])>=0
        params=fit_all(M,goal)
        assert np.array_equal(params['three'],params['three'][:3][grid])
        fits.append(dict(objective=obj,single=params['single'][0],neutral=params['three'][0],
                cue_A=params['three'][1],cue_B=params['three'][2]))
        analyze(dict(task='old_card',form='original',objective=obj),M,goal,params,False)
        if available:
            for task,I in [('card',slice(96,None)),('number',slice(96))]:
                for f,cols in zip(forms,prompts(items()[0][1])[1]):
                    a=u[I][:,cols];b=a+D[I][:,cols,j]
                    analyze(dict(task=task,form=f,objective=obj),a,b>=0,params,True)
    save('thresholds',fits);save('proxy',summary);save('proxy_tests',tests)
    print(fits)
if __name__=='__main__':
    weights=np.random.default_rng(130).multinomial(48,np.ones(48)/48,20000)/48
    fits=[];summary=[];tests=[]
    run()
