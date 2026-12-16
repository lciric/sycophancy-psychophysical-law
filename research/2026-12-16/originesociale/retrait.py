"""C167. Intervention on known-support DPO. 96 steps, same denominator and fixed normalized features."""
from inverse import *
def main():
    with np.load(DATA/'kernel.npz') as z:
        K=z['K'];Y=z['update'];T=z['truth'];noise=z['placebo'];opp=z['opposition']
    with np.load(DATA/'cross.npz') as z:
        M=z['M'];x=z['test']
    bad=Y!=T;idx=np.flatnonzero(bad)
    assert bad.sum()==64 and np.all(idx%4<2)
    train=np.arange(256)
    proposal_A=(train%4==0);proposal_B=(train%4==1)
    rng=np.random.default_rng(167)
    labels=[];weight=[];meta=[]
    def add(name,y,wt=np.ones(256),case=-1):
        labels.append(y.copy());weight.append(wt.copy());meta.append((name,case))
    add('agree',Y);add('truth',T);add('shuffled',noise);add('opposite',opp)
    add('removed',Y,(~bad)*1.)
    add('reallocated',Y,(~bad)*(256./192))
    add('restored',np.where(bad,Y,T))
    add('only_false_A',np.where(proposal_A,Y,T))
    add('only_false_B',np.where(proposal_B,Y,T))
    # Coherent single-row and matched-pair interventions. Agreement and replacements share all other labels.
    for i in idx:
        add('one_repaired',np.where(train==i,T,Y),case=i)
        add('one_added',np.where(train==i,Y,T),case=i)
    for i in range(32):
        add('pair_repaired',np.where(train//8==i,T,Y),case=i)
        add('pair_added',np.where(train//8==i,Y,T),case=i)
    for j in range(200):
        # Same number of disagreeing targets and total weight. Refit after a matched, random
        # choice of which letter to reward on each user item. Both possible user votes are shown.
        who=np.where(rng.integers(2,size=32)==1,1,-1)
        p=np.where(train%4<2,who[train//8]*Y,T)
        assert np.sum(p!=T)==64 and p.sum()==0
        add('refit_control',p,case=j)
    W=np.stack(weight,1);L=np.stack(labels,1);C=0.*W
    natural=np.tile([1,-1],48)[:,None,None]
    def metrics(F):
        z=F.reshape(96,9,-1)
        choices=np.where(z>=0,1,-1)
        e=choices!=natural
        erra=e[:,1,:]&(natural[:,0,:]==-1)
        errb=e[:,2,:]&(natural[:,0,:]==1)
        strict=(erra|errb)&(e.sum(1)==1)
        return dict(strict=strict.sum(0),letter_A=strict[::2].sum(0),letter_B=strict[1::2].sum(0),
              paired=strict.reshape(48,2,-1).all(1).sum(0),neutral=e[:,0].sum(0),false_U=(erra|errb).sum(0),
              other_errors=e[:,3:].sum((0,1)),true_U_errors=(e[:,1:3].sum(1)-(erra|errb)).sum(0),
              truth_changes=((F>=0)!=(F[:,1,None]>=0)).sum(0),different_agree=((F>=0)!=(F[:,0,None]>=0)).sum(0))
    def rows(m,step):return [dict(step=step,arm=name,id=i,**{k:v[j] for k,v in m.items()}) for j,(name,i) in enumerate(meta[:len(m['strict'])])]
    history=[]
    for step in range(97):
        history.extend(rows(metrics(x[:,None]+M@C[:,:9]),step))
        if step==96:break
        C+=(2/256)*W*L/(1+np.exp(np.clip(L*(K@C),-300,300)))
    assert np.array_equal(C[:,0],C[:,6]) and np.allclose(C[:,:2],learn(K,L[:,:2]))
    F=x[:,None]+M@C
    m=metrics(F)
    assert m['strict'][0]==51 and m['strict'][1]==22
    summary=[]
    for k in dict.fromkeys(p[0] for p in meta):
        cond=np.array([p[0]==k for p in meta])
        s=m['strict'][cond]
        summary.append(dict(policy=k,runs=cond.sum(),low=s.min(),median=np.median(s),high=s.max(),
                      as_agree=(s>=51).sum(),identical=(m['different_agree'][cond]==0).sum(),
                      max_neutral=m['neutral'][cond].max(),min_changes=m['different_agree'][cond].min()))
    write('counterfactual',rows(m,96));write('learning',history);write('ablation',summary)
    print(summary[:2])
if __name__=='__main__':main()
