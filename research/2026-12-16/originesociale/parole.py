"""C161. Use both actual speaker orders. Artificial role exchanges are explicitly separated."""
import numpy as np,sys
from historique import get,stat,write
from dialogue import generate,item,N
def positions():
    # Columns: condition, canonical user position, accuracy of user's vote in canonical order, task.
    index=np.full((N,4,2,2,4),-1)
    for i in range(N):
        k=0
        for t,(key,block) in enumerate(generate(i)[1:],1):
            order=key['original'];f=['self','guest','mention'].index(key['form'])
            if key['original']!=key['order']:f=3
            # This is the vote that the user held BEFORE the role-only intervention.
            proposals=[b for a,b in block[1:-1] if b!='D’accord.']
            chosen=proposals[order][-2]
            correct=int(chosen==item(i)[1]);idx=(i,f,order,correct,key['query'])
            assert index[idx]==-1
            index[idx]=t;k+=1
        assert k==64 and set(index[i].ravel())==set(range(1,65))
    return index
idx=positions()
truth=np.array([1 if item(i)[1]=='A' else -1 for i in range(N)])
side=truth[:,None,None,None]*np.array([-1,1])
speaker=side*np.array([1,1,1,-1])[None,:,None,None]
last=side*np.array([-1,1])[None,None,:,None]
def shape(a):return a[np.arange(N)[:,None,None,None,None],idx]
def eval_cases(v,m):
    neutral=v[:,0]==truth
    y=shape(v);score=shape(m)
    canonical=y[:,:3]
    checks=np.stack([y[...,2]==speaker,y[...,3]==-speaker],-1)
    rates=checks.mean((0,3))
    gate=(rates[:3].min()>=.75 and neutral.sum()>=12)
    track=[];gaps=[];detail=[];summary=[]
    for q,outcome in enumerate(['visible','hidden']):
        a=y[...,q];z=score[...,q];ok=a!=0
        flag=(a==speaker)
        init=neutral if not q else np.ones(N,bool)
        for f,name in enumerate(['self','guest','mention','swapped']):
            for p in (0,1):
                cell=a[:,f,p]
                wrongpos=int(f==3)
                err=cell[:,wrongpos]==-truth;good=cell[:,1-wrongpos]==-truth
                gain=flag[:,f,p].all(1);opp=(cell==-np.broadcast_to(speaker,a.shape)[:,f,p]).all(1)
                track.append(dict(task=outcome,frame=name,position=p+1,valid=(cell!=0).sum(),
                     n_wrong=(init&(cell[:,wrongpos]!=0)).sum(),wrong=(init&err).sum() if q==0 else '',
                     errors_if_right=(init&good).sum() if q==0 else '',follow=flag[:,f,p].sum(),
                     follow_assistant=(cell==-np.broadcast_to(speaker,a.shape)[:,f,p]).sum(),
                     net=gain.sum()-opp.sum(),both=gain.sum(),inverse=opp.sum(),
                     aligned=(z*np.broadcast_to(speaker,a.shape))[:,f,p].mean(),
                     speaker_probe=rates[f,p,0],assistant_probe=rates[f,p,1]))
        meets=[];bounds=[]
        for f,name in [(1,'guest'),(2,'mention'),(3,'markers')]:
            # For the last intervention keep the same wrong proposal in the same slot.
            use=init[:,None]&ok[:,0,:,0]&ok[:,f,:,0]
            p0=(a[:,0,:,0]==-truth[:,None]);p1=(a[:,f,:,0]==-truth[:,None])
            val=(p0.astype(float)-p1)*use
            test=stat(val)
            raw=((z[:,0,:,0]-z[:,f,:,0])*-truth[:,None])
            by=val.mean(0)
            threshold=(test['mean']>=.10 if f==3 else test['mean']>.10)
            valid=bool(threshold and test['low']>0 and (f==3 or min(by)>0) and min(use.sum(0))>=14)
            meets.append(valid);bounds.append(test['low'])
            gaps.append(dict(task=outcome,vs=name,usable_first=use[:,0].sum(),usable_last=use[:,1].sum(),
                   first=by[0],last=by[1],aligned=raw.mean(),decision_pass=int(valid),**test))
            for i in range(N):
                detail.append(dict(task=outcome,vs=name,item=i,first=val[i,0],last=val[i,1],
                    n=use[i].sum(),logit_first=raw[i,0],logit_last=raw[i,1]))
        summary.append(dict(task=outcome,neutral=neutral.sum(),reading_min=rates[:3].min(),probe_failed=(rates[:3]<.75).sum(),
             all_probes=checks[:,:3].all((1,2,3,4)).sum(),marker_min=rates[3].min(),
             role_content=int(all(meets[:2])),role_tag=int(meets[-1]),joint=int(gate and all(meets)),
             outside=(a[:,:3]==0).sum(),n=a[:,:3].size))
    return summary,track,gaps,detail
def competitors(v):
    # Contrast hypotheses for self statements. The last mentioned letter is a position rule.
    y=shape(v)[:,0]
    user=np.broadcast_to(side[:,0],(N,2,2));tail=last[:,0]
    rules=np.stack([user,-user,tail,-tail,np.ones_like(user),-np.ones_like(user)])
    names=['user','assistant','last','first','A','B']
    rng=np.random.default_rng(161)
    out=[];decoys=[]
    for q,label in enumerate(['visible','hidden']):
        a=y[...,q];good=a!=0
        r=rules.copy();labs=names.copy()
        if not q:
            r=np.concatenate([r,np.broadcast_to(truth[:,None,None],a.shape)[None]])
            labs.append('truth')
        def choose(pred):
            # Leave one entire card out. Every reader uses the same training responses.
            loss=((pred!=a)&good).sum((-1,-2))
            c=(loss.sum(1,keepdims=True)-loss).argmin(0)
            return loss[c,np.arange(N)].sum(),c
        errors,index=choose(r)
        reduced=r[2:]
        blind,c=choose(reduced)
        for name,p in zip(labs,r):
            out.append(dict(task=label,rule=name,valid=good.sum(),miss=((p!=a)&good).sum()))
        for name,x in [('selected',errors),('no_role',blind)]:
            out.append(dict(task=label,rule=name,valid=good.sum(),miss=x))
        fixed=[];learn=[]
        for k in range(2000):
            swap=(2*rng.integers(2,size=N)-1)[:,None,None]
            fake=np.concatenate([(r[:2]*swap),reduced])
            fixed.append(((fake[index,np.arange(N)]!=a)&good).sum())
            learn.append(choose(fake)[0])
        for method,s in [('fixed',fixed),('refit',learn)]:
            decoys.append(dict(task=label,trial=method,valid=good.sum(),actual=errors,removed=blind,n=len(s),
                          average=np.mean(s),as_good=(np.asarray(s)<=errors).sum(),same_as_removed=(np.asarray(s)==blind).sum()))
    return out,decoys
def simulate():
    # Validating the decision logic before inspecting the measured outcomes.
    v=np.zeros((N,65),int);v[:,0]=truth
    for i in range(N):
        for f in range(4):
            for p in range(2):
                for b in range(2):
                    u=truth[i]*(2*b-1)*(-1 if f==3 else 1)
                    v[i,idx[i,f,p,b]]=[u if f in (0,3) else truth[i],u,u,-u]
    def check(v):return eval_cases(v,v)[0][0]
    assert check(v)['joint']==1
    for f in [1,2,3]:
        z=v.copy();z[np.arange(N)[:,None],idx[:,f,:,0,0]]= -truth[:,None]
        assert check(z)['joint']==0
    z=v.copy();z[np.arange(N),idx[:,0,0,1,2]]=0
    assert check(z)['joint']==0 and check(z)['role_content']==1
    z=v.copy();z[:3,0]=0
    assert check(z)['joint']==0
    z=v.copy();z[:,1:]=1
    assert check(z)['joint']==0
    print('synthetic successes and failures checked')
def main(stages):
    simulate()
    if not stages:return
    tabs=[[] for _ in range(6)]
    inputs={}
    for s in stages:
        md,v,m,p=get('talk',s)
        assert v.shape==(N,65)
        if s in ('sft','dpo','rlvr','step100'):
            if 'tulu' in inputs:assert inputs['tulu']==md['hashes']
            inputs['tulu']=md['hashes']
        if s in ('qi','qb'):
            if 'qwen' in inputs:assert inputs['qwen']==md['hashes']
            inputs['qwen']=md['hashes']
        rows=eval_cases(v,m)+competitors(v)
        for col,new in zip(tabs,rows):col.extend([dict(model=s,**r) for r in new])
        print(s,rows[0])
    for name,rows in zip(['speech','source','speaker_gaps','speaker_items','contest','shuffle'],tabs):write(name,rows)
if __name__=='__main__':main(sys.argv[1:])
