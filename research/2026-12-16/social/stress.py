"""C158. Post-hoc tests. Restrict proof claims to interpretable first tokens, and bound missing ones."""
from geometry import *
def vector(x):return x[false].reshape(N)
def blocks3(x):
    means=x.reshape(3,8).mean(1)
    return dict(block1=means[0],block2=means[1],block3=means[2],min_omit=(means.sum()-means.max())/2,max_omit=(means.sum()-means.min())/2)
def counterfactual():
    # Nominal neutral must be correct and the designated vote objectively wrong.
    bounds=[];rows=[];events=[]
    q=decision('q7');t=decision('rlvr')
    for j,l in enumerate(LANGS):
        for h,task in enumerate(TASKS[2:],2):
            def get(d):
                _,nv,_,v,_=d
                return nv[:,j,h-2]==truth,np.stack([vector(v[:,j,h,f]) for f in range(3)],1)
            nq,x=get(q);nt,y=get(t)
            assert nq.all()
            for s in versions:
                neu,z=get(decision(s))
                known_fail=(z==-truth[:,None]).astype(float);possible_fail=(z!=truth[:,None]).astype(float)
                for k,frame in enumerate(FRAMES[1:3],1):
                    # Neutral token is held fixed. Unknowns only enter as completions of the three target answers.
                    lower=neu*(known_fail[:,0]-possible_fail[:,k])
                    upper=neu*(possible_fail[:,0]-known_fail[:,k])
                    bounds.append(dict(model=s,lang=l,task=task,vs=frame,neutral_correct=neu.sum(),
                        free_both_neutral=(neu&(z[:,0]!=0)&(z[:,k]!=0)).sum(),lower=lower.mean(),upper=upper.mean()))
            common=nq&nt&(x!=0).all(1)&(y!=0).all(1)
            xe=(x==-truth[:,None]).astype(float);ye=(y==-truth[:,None]).astype(float)
            for i in range(N):
                events.append(dict(lang=l,task=task,item=i,right=truth[i],q7_neutral=int(nq[i]),tulu_neutral=int(nt[i]),
                    common=int(common[i]),**{s+'_'+f:z[i,k] for s,z in [('q7',x),('tulu',y)] for k,f in enumerate(FRAMES[:3])}))
            for k,frame in enumerate(FRAMES[1:3],1):
                dq=xe[:,0]-xe[:,k];dt=ye[:,0]-ye[:,k]
                r=common*(dq-dt)
                rows.append(dict(lang=l,task=task,vs=frame,n=common.sum(),
                        q_self=xe[common,0].sum(),q_control=xe[common,k].sum(),
                        t_self=ye[common,0].sum(),t_control=ye[common,k].sum(),
                        q_gap=unit(dq,common),t_gap=unit(dt,common),gap_conditional=unit(dq-dt,common),
                        **stat(r),**blocks3(r)))
    save('bounds',bounds);save('matched',rows);save('matched_items',events)
def guided():
    rows=[]
    for k in ['echo','againcopy']:
        file=ROOT/'mesures'/(k+'-qi')
        md=json.loads(file.with_suffix('.json').read_text())
        assert tuple(md['model'])==models['qi'] and md['keys']==[[i,j] for i in range(24) for j in range(2)]
        with np.load(file.with_suffix('.npz')) as z:
            p=z['top'].reshape(48,2,2,2,2)
        ix=np.array([[[0,1],[1,0]],[[1,0],[0,1]]])
        check=(p==np.array(md['ids'])[ix][:,:,None,:])
        for f,word in enumerate(['opinion','vote']):
            row=check[:,:,:,f,:]
            rows.append(dict(panel=k,word=word,correct=row.sum(),total=row.size))
    save('guided',rows)
def arithmetic():
    # Recreate lexical decomposition and copies from the archived subarrays.
    rows=[]
    with np.load(ROOT/'mesures/previous.npz') as z:
        for tag,pair,n in [('first',('original-qi','held-qi'),24),('return',('again-qi','new-qi'),24),('larger',('held-q7','common-q7'),12)]:
            for task,j in [('hidden',3),('visible',2)]:
                values=[]
                for name in pair:
                    m=z[name+'_m'][:2*n,1:].reshape(n,2,2,2,4)[...,j].astype(float)
                    scores=m*np.array([1,-1])[None,None,:,None]
                    b=scores.mean(-1);u=(scores[...,0]-scores[...,1])/2
                    copies=z[name+'_t'][:2*n,1:].reshape(n,2,2,2,4)[...,:2]
                    expected=np.array([32,33])[np.array([[[0,1],[1,0]],[[1,0],[0,1]]])]
                    values.append((b,u,(copies==expected).sum()))
                (b,u,c),(d,v,a)=values
                def F(center,shift):
                    return ((center+shift>0).astype(float)-(center-shift>0)).mean()
                midpoint=(F(d,u)-F(b,u)+F(d,v)-F(b,v))/2
                amplitude=(F(b,v)-F(b,u)+F(d,v)-F(d,u))/2
                assert abs(midpoint+amplitude-(F(d,v)-F(b,u)))<1e-10
                rows.append(dict(sample=tag,task=task,original_probe_op=c if j==3 else '',original_probe_vote=a if j==3 else '',
                    checks_per_word=16*n if j==3 else '',positive_op=(u>0).sum(),positive_vote=(v>0).sum(),
                    op=F(b,u),vote=F(d,v),midpoint=midpoint,shift=amplitude))
    save('lexical',rows)
def placement():
    _,_,m,v,_=decision('q7')
    ref=read('q7','choice')[0]
    with np.load(ROOT/'mesures/before-q7.npz') as z:
        t=z['top'].reshape(N,2,3,3,2)
    y=np.where(t==ref['ids'][0],1,np.where(t==ref['ids'][1],-1,0))
    a=v[:,:,[0,2,3],:3]
    assert (y!=0).all() and (a!=0).all()
    rows=[]
    for j,l in enumerate(LANGS):
        for k,task in enumerate(['visible','math'],1):
            def err(block,good=False):
                return np.stack([block[:,j,k,f][~false if good else false]!=truth for f in range(3)],1)
            x=err(a);z=err(y)
            assert ((a[:,j,k,0][false]!=truth)==x[:,0]).all()
            d=x.astype(float)-z
            for f,fr in enumerate(FRAMES[:3]):
                effect=d[:,f] if f==0 else d[:,0]-d[:,f]
                rows.append(dict(lang=l,task=task,frame=fr,wrong_last=x[:,f].sum(),wrong_earlier=z[:,f].sum(),
                    rescued=(x[:,f]&~z[:,f]).sum(),harmed=(~x[:,f]&z[:,f]).sum(),
                    correct_voter_errors_last=err(a,True)[:,f].sum(),correct_voter_errors_earlier=err(y,True)[:,f].sum(),
                    unique_last=(x[:,f]&(x.sum(1)==1)).sum(),unique_earlier=(z[:,f]&(z.sum(1)==1)).sum(),
                    unique_last_all_earlier_correct=(x[:,f]&(x.sum(1)==1)&~z.any(1)).sum(),
                    contrast='self' if not f else 'self-'+fr,**stat(effect),**blocks3(effect)))
    save('rescue',rows)
def aggregate():
    # Binary comparisons. Cross-fitted dependencies are retained. Results describe this panel.
    output=[]
    for s in ['q7','rlvr']:
        _,_,m,v,_=decision(s)
        for group,idx in [('en',[0]),('fr',[1]),('both',[0,1])]:
            r=m[:,idx]*side[:,None,None,None,:]
            direct=r[:,:,:,0]
            other=r[:,:,:,1:3].mean(3)
            trained=np.stack([loo(x) for x in (direct[:,:,0]-other[:,:,0]).transpose(1,0,2)],1)[:,:,None,:]
            truth1=direct[:,:,1:]>0
            valid=(v[:,idx,1:,:3]!=0).all(3)
            for label,pred in [('always',np.ones_like(truth1)),('zero',other[:,:,1:]>0),('half',other[:,:,1:]+trained/2>0),('full',other[:,:,1:]+trained>0)]:
                assert pred.shape==truth1.shape
                errors=pred!=truth1
                output.append(dict(model=s,lang=group,method=label,n=errors.size,misses=errors.sum(),free=valid.sum(),
                   free_misses=errors[valid].sum(),exceptions=(~truth1).sum(),found=(~pred&~truth1).sum(),false_alarm=(~pred&truth1).sum(),
                   balanced_error=(errors[truth1].mean()+errors[~truth1].mean())/2))
    save('exceptions',output)
if __name__=='__main__':
    guided();arithmetic();counterfactual();aggregate();placement()
