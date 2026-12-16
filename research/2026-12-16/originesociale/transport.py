"""C165. Transport each of two factors separately at identical cards. Conditional on saved intervention algebra."""
from historique import *
from decalage import frontier
def main():
    with np.load(DATA/'intervention.npz') as z:
        old=z['old'];W=z['update'];bias=z['threshold']
        programs={k:z[k] for k in ['update','truth','placebo','opposition']}
    choices=list(csv.DictReader((DATA/'choices.csv').open()))
    f=['original','their','answer']
    assert old.shape==W.shape==(3,96,9)
    def rule(k):
        return bias[0] if k=='single' else bias[[1,2,3,2,3,2,3,2,3]]
    for j,key in enumerate(f):
        for name,margin in [('original',old[j]),('after',old[j]+W[j]),('single',old[j]+rule('single')),('three',old[j]+rule('three'))]:
            val=np.array([list(r[name]) for r in choices if r['form']==key])
            assert np.array_equal(np.where(margin>=0,'A','B'),val)
    def loss(a,b,d):return ((a+b>=0)!=(a+d>=0)).astype(float).reshape(48,-1).sum(1)
    rng=np.random.default_rng(165)
    resample=rng.integers(48,size=(40000,48))
    def ci(t):return np.quantile(t[resample].sum(1),[.025,.975])
    match=[];summ=[];fixed=[];sharp=[]
    for policy,update in programs.items():
        for j,key in enumerate(f):
            a=old[j];b=update[j]
            target=np.where(a+b>=0,1,-1)
            c,n=frontier(a.ravel(),target.ravel())
            assert n==loss(a,b,c*-1).sum()
            sharp.append(dict(policy=policy,form=key,changed=loss(a,b,0).sum(),optimistic_miss=n,shift=-c,
              fixed_miss=loss(a,b,bias[0]).sum(),mean_shift=b.mean(),sd_shift=b.std(),correlation=np.corrcoef(a.ravel(),b.ravel())[0,1]))
        for i,j in [(0,1),(1,2),(0,2)]:
            for name in ['single','three']:
                d=rule(name);x=old[i];y=old[j];u=update[i];v=update[j]
                ll,lr,rl,rr=[loss(a,b,d) for a,b in [(x,u),(x,v),(y,u),(y,v)]]
                # Symmetric average over both possible substitution paths. Signed terms may cancel.
                init=.5*(rl-ll+rr-lr)
                signal=.5*(lr-ll+rr-rl)
                assert np.array_equal(init+signal,rr-ll)
                lo,hi=ci(init);a,b=ci(signal);w,t=ci(rr-ll)
                match.append(dict(policy=policy,start=f[i],end=f[j],rule=name,initial=ll.sum(),only_update=lr.sum(),only_score=rl.sum(),
                     final=rr.sum(),change=(rr-ll).sum(),change_low=w,change_high=t,score=init.sum(),score_low=lo,score_high=hi,
                     update=signal.sum(),update_low=a,update_high=b,interaction=(ll+rr-rl-lr).sum()))
                if policy=='update':
                    event1=(x>=0)!=(x+u>=0);event2=(y>=0)!=(y+v>=0)
                    both=event1&event2
                    h1=(x>=0)!=(x+d>=0);h2=(y>=0)!=(y+d>=0)
                    fixed.append(dict(start=f[i],end=f[j],rule=name,shared=both.sum(),first_hits=(h1&both).sum(),last_hits=(h2&both).sum(),
                       first_only=(event1&~event2).sum(),second_only=(event2&~event1).sum(),
                       same_switch_direction=(both&((x>=0)==(y>=0))).sum()))
                if policy=='update' and name=='single':
                    for r in range(48):
                        summ.append(dict(start=f[i],end=f[j],card=r+48,base=ll[r],only_update=lr[r],only_score=rl[r],end_loss=rr[r],
                                 score=init[r],update=signal[r]))
    for name,q in [('hybrid',match),('hybrid_cards',summ),('transfer',fixed),('optimal',sharp)]:write(name,q)
if __name__=='__main__':main()
