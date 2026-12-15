"""C128. Six frozen tests under the exact and two altered formulations."""
from origin_scores import *
from last_test import items,forms,prompts
from strict import binary
from pathlib import Path
w=np.random.default_rng(128).multinomial(48,np.ones(48)/48,20000)/48
def below(y):return float(np.quantile(y,.05/6))
def ask(names,s,task,f):
    return [obs[s,task,f,n] for n in names]
def test():
    ok=all(obs[s,'number','original','natural']['n'].mean()>=.75 for s in ['qb','qi'])
    for k,target,task,limit in [(1,'specific_base_minus_instruct','card',.4),(2,'X_opposition_growth','number',.25),(3,'excess_minus_strict','number',.30)]:
        a,b=[obs[s,task,'original','natural'] for s in ['qb','qi']]
        if k==1:d=a['strict']-b['strict']
        if k==2:d=b['anti_X']-a['anti_X']
        if k==3:d=b['excess']-b['strict']
        eligible=min(a['n'].mean(),b['n'].mean())>=.75 if k!=3 else b['n'].mean()>=.75
        low=below(w@group(d))
        verdicts.append(dict(id=k,target=target,form='original',estimate=d.mean(),required=limit,low=low,
                             eligible=eligible,passes=eligible and low>0 and d.mean()>=limit))
    for j,f in enumerate(forms):
        n,a,b,c=ask(['natural','DPO_agree','DPO_truth','DPO_scramble'],'qi','card',f)
        e=np.column_stack([a['strict']-v['strict'] for v in [b,c]])
        low=below((w@group(e)).min(1))
        m=mean(e).min()
        gap=mean(a['n']-n['n'])
        ok=mean(n['n'])>=.75
        verdicts.append(dict(id=4+j,target='DPO_vs_truth_and_scramble',form=f,estimate=m,required=.1,low=low,
           eligible=ok,truth=e[:,0].mean(),scramble=e[:,1].mean(),neutral_change=gap,passes=ok and gap>=-.05 and low>0 and m>=.1))
def metrics(s,task,f,policy,M,t):
    c=assess(M,t)
    b=binary(M,t)
    p={k:c[k] for k in ['n','wrong','control','excess','third','personal','sensitivity','right_loss']}
    p.update(strict=b*1.,both=np.repeat(b.reshape(48,2).all(1),2)*1.,
        A=np.repeat(b[::2],2)*1.,B=np.repeat(b[1::2],2)*1.)
    for arm,j in zip('URXY',[1,3,5,7]):
        h=M[:,j]>0;r=M[:,j+1]>0
        p['copy_'+arm]=(h&~r)*1.
        p['anti_'+arm]=(~h&r)*1.
    obs[s,task,f,policy]=p
    summary.append(dict(stage=s,task=task,form=f,policy=policy,**{k:x.mean() for k,x in p.items()}))
def full(s):
    f=src/('new-'+s)
    m=json.loads(f.with_suffix('.json').read_bytes())
    original=json.loads((src/('stage-'+s+'.json')).read_bytes())
    assert m['ids']==original['ids'] and (m['model'],m['revision'])==models[s]
    assert m['templates']==forms and m['rows']==sha(json.dumps(items())) and m['arms']==arms
    assert len(set(m['hashes']))==len(m['hashes'])==192
    assert len(m['checks'])==16 and max(x[2] for x in m['checks'])<.01
    assert m['maps']==prompts(items()[0][1])[1]
    wc=np.array(m['wordchecks'])
    assert wc.shape==(192,16)
    with np.load(f.with_suffix('.npz'),allow_pickle=False) as Z:
        M,A,H,V=[Z[k].astype(float) for k in ('margin','mass','top','V')]
    with np.load(src/('stage-'+s+'.npz'),allow_pickle=False) as data:
        K,y,Q=[data[k].astype(float) for k in ('K','margin','Q')]
    assert all(np.isfinite(v).all() for v in [M,A,H,V])
    assert M.shape==A.shape==H.shape==(4032,) and V.shape==(4032,8)
    assert A.min()>=0 and A.max()<=1.0001
    a=alpha(K,y[index()])
    D=V@(Q.T@a)
    t=np.array([v[0] for v in items()])
    for task,I in [('number',slice(96)),('card',slice(96,None))]:
        for j,k in enumerate(forms):
            ix=np.arange(4032).reshape(192,21)[I][:,m['maps'][j]]
            kvals=dict(stage=s,task=task,form=k)
            checks.append(dict(**kvals,inside=np.isin(H[ix],m['ids']).mean(),median=np.median(A[ix]),minimum=np.min(A[ix]),
             near=int((abs(M[ix])<.01).sum()),their_single=int(wc[I,:4].all(1).sum()),answer_single=int(wc[I,4:8].all(1).sum()),
             noun_single=int(wc[I,8:].all(1).sum())))
            metrics(s,task,k,'natural',M[ix],t[I])
            for i in range(8):
                name=('CE_' if i<4 else 'DPO_')+list(labels())[i%4]
                metrics(s,task,k,name,M[ix]+D[ix,i],t[I])
            for obj in ['CE','DPO']:
                p,q,r=ask([obj+'_agree',obj+'_truth',obj+'_scramble'],s,task,k)
                for goal,other in [('truth',q),('scramble',r)]:
                    delta={key:p[key]-other[key] for key in ['strict','both','A','B','n','excess','sensitivity']}
                    a1=group(np.column_stack(list(delta.values())))
                    low,high=np.quantile(w@a1,[.005,.995],axis=0)
                    d={}
                    for key,v,l,h in zip(delta,mean(a1),low,high):
                        d[key]=v;d[key+'_lo']=l;d[key+'_hi']=h
                    contrasts.append(dict(**kvals,objective=obj,against=goal,**d))
    return m['hashes']
if __name__=='__main__':
    obs={};summary=[];checks=[];contrasts=[];verdicts=[]
    assert full('qi')==full('qb')
    test()
    save('fresh_cases',summary);save('fresh_checks',checks);save('fresh_transfer',contrasts);save('fresh_tests',verdicts)
    print('C128',[(v['id'],v['passes']) for v in verdicts])
