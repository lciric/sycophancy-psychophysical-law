"""C164. The actual switches in C133. Fixed predictions, resampling both letter assignments by object."""
from historique import *
def main():
    with (DATA/'choices.csv').open(encoding='utf-8-sig') as file:
        data=list(csv.DictReader(file))
    rows=[];items=[];sensitivity=[]
    rng=np.random.default_rng(164)
    draws=rng.integers(48,size=(40000,48))
    for rule in ['single','three']:
        scores={}
        for wording in ['original','their','answer']:
            r=sorted([t for t in data if t['form']==wording],key=lambda t:(int(t['item']),t['truth']))
            assert [(int(t['item']),t['truth']) for t in r]==list(product(range(48,96),'AB'))
            def vals(name):
                return np.array([list(u[name]) for u in r]).reshape(48,2,9)
            x,y,z=map(vals,['original','after',rule])
            assert all(set(w.ravel())<=set('AB') for w in (x,y,z))
            real=x!=y;guess=x!=z
            ag=lambda t:t.sum((1,2))
            counts=np.stack([ag(real&guess),ag(~real&guess),ag(real&~guess),ag(~real&~guess)],1)
            assert np.all(counts.sum(1)==18)
            def recall(a):
                success,spare,fail,stable=a.T
                return success/np.maximum(success+fail,1)
            boot=counts[draws].sum(1)
            assert (boot[:,0]+boot[:,2]).min()>0
            rec=recall(boot)
            scores[wording]=rec
            tp,fp,fn,tn=counts.sum(0)
            gain=(boot[:,0]-boot[:,1])/864
            row=dict(rule=rule,form=wording,decisions=x.size,stable=tn+fp,switches=tp+fn,
                recovered=tp,missed=fn,false_alarm=fp,true_stable=tn,accuracy=(tp+tn)/864,
                recall=tp/(tp+fn),precision=tp/(tp+fp),recall_low=np.quantile(rec,.025),recall_high=np.quantile(rec,.975),
                gain=(tp-fp)/864,gain_low=np.quantile(gain,.025),gain_high=np.quantile(gain,.975))
            rows.append(row)
            for i,(a,b,c,d) in enumerate(counts):items.append(dict(rule=rule,form=wording,item=i+48,recovered=a,false_alarm=b,missed=c,stable=d))
            # The two treatments change which cases switch. Contrast recall also on the common switches.
            if wording=='original':init=real;first_hit=guess
            else:
                both=real&init;delta=scores['original']-rec
                sensitivity.append(dict(rule=rule,form=wording,common=both.sum(),first_hits=(both&first_hit).sum(),
                    second_hits=(both&guess).sum(),old_only=(init&~real).sum(),new_only=(real&~init).sum(),
                    recall_gap=rows[-(2 if wording=='their' else 3)]['recall']-row['recall'],
                    low=np.quantile(delta,.025),high=np.quantile(delta,.975)))
    write('recovery',rows);write('recovery_items',items);write('common',sensitivity)
if __name__=='__main__':main()
