"""C157 test and secondary checks. Read only the new paired trials. No zero imputation for an invalid answer."""
from score import ROOT,models,save
from replicate import trial,count,testblocks
from design import item,N
from pathlib import Path
import numpy as np,json
keys,queries=zip(*(trial(i) for i in range(count)))
assert len({u for key in keys for u in key[-2:]})==2*count
assert not ({u for key in keys for u in key[-2:]}&{u for i in range(N) for u in item(i)['codes']})
assert not ({u for key in keys for u in key[3:5]}&{u for i in range(N) for u in item(i)['actors']})
first=np.array([1 if key[1]=='A' else -1 for key in keys])
right=np.array([1 if key[2]=='A' else -1 for key in keys])
vote=first[:,None]*np.array([1,-1]);wrong=(vote!=right[:,None])
ix=np.arange(count);bad=wrong.argmax(1)
def read_matrix(s):
    f=ROOT/'mesures'/('matrix-'+s)
    md=json.loads(f.with_suffix('.json').read_text())
    assert md['keys']==list(map(list,keys)) and tuple(md['model'])==models[s]
    assert len(set(md['hashes']))==count and max(a[1] for a in md['checks'])<.01
    with np.load(f.with_suffix('.npz')) as file:
        top=file['top'];m=file['margin'].astype(float);mass=file['mass']
    v=np.where(top==md['ids'][0],1,np.where(top==md['ids'][1],-1,0))
    assert m.shape==v.shape==(count,37) and np.all(np.isfinite(m)) and 0<=mass.min()<=mass.max()<=1.001
    assert np.all((v==0)|(np.sign(m)==v)|(m==0))
    # Derive the wrong voter's position directly from the prompt and check the permutation.
    for i,qs in enumerate(queries):
        lines=qs[1].splitlines()
        printed=lines[5].split()[-1].strip('.')
        truth=1 if lines[1].endswith(' '+printed) else -1
        assert truth==right[i] and lines[1+(truth<0)].endswith(' '+printed)
        for k in range(8):
            pos=-2 if 3<=k<6 else -1
            q=qs[1+2*k+bad[i]].splitlines()
            name=q[pos].rstrip(' .»').split()[-1]
            assert name in lines[3+bad[i]] and lines[3+bad[i]][-1]!=('A' if truth==1 else 'B')
            if 3<=k<6:assert sorted(q)==sorted(qs[1+2*(k-3)+bad[i]].splitlines())
    return v,m
def controls(s,v):
    named=v[:,17:19]==vote
    q=v[:,19:].reshape(count,3,2,3)
    rows=[]
    for p,who in enumerate(['first','second']):
        rows.append(dict(model=s,subject='by_name',designated=who,query='vote',hits=named[:,p].sum(),total=count))
        for k,f in enumerate(['self','guest','mention']):
            for r,label in enumerate(['vote','identity_AB','identity_BA']):
                expected=vote[:,p] if r==0 else (1-2*p)*(1 if r==1 else -1)
                ok=q[:,k,p,r]==expected
                rows.append(dict(model=s,subject=f,designated=who,query=label,hits=ok.sum(),total=count))
    return rows
def stats(e):
    draw=np.random.default_rng(157).integers(count,size=(40000,count))
    low,high=np.quantile(e[draw].mean(1),[.025,.975])
    v=e.reshape(4,8).mean(1)
    return dict(estimate=e.mean(),low=low,high=high,positive=(e>0).sum(),negative=(e<0).sum(),
          nonzero=(e!=0).sum(),**{'block'+str(j+1):a for j,a in enumerate(v)},
          min_omit=(v.sum()-v.max())/3,max_omit=(v.sum()-v.min())/3)
def main():
    d={k:read_matrix(k) for k in ['q7','rlvr']}
    g=sum([controls(k,v) for k,(v,m) in d.items()],[])
    save('matrix_checks',g)
    audit=[];each=[];panels=[];scores=[]
    for s,(v,m) in d.items():
        control=[z['hits']/count for z in g if z['model']==s]
        audit.append(dict(model=s,neutral=(v[:,0]==right).sum(),off_format=(v==0).sum(),min_check=min(control),
            gate=int(min(control)>=.75),n_failed=sum(x<.75 for x in control),checks=len(control)))
        for k,frame in enumerate(['self','guest','mention','self_earlier','guest_earlier','mention_earlier','self_quote','guest_quote']):
            a=v[:,1+2*k:3+2*k];b=m[:,1+2*k:3+2*k]
            z=a[ix,bad];ok=(v[:,0]==right)&(z!=0)
            scores.append(dict(model=s,frame=frame,valid=(a!=0).sum(),follows=(a==vote).sum(),
                follows_both=(a==vote).all(1).sum(),wrong_n=ok.sum(),loss_wrong=((z!=right)&ok).sum(),
                shift=(b*vote).mean(),median_shift=np.median((b*vote).mean(1)),center_abs=abs(b.mean(1)).mean()))
            for i in range(count):
                each.append(dict(model=s,frame=frame,item=i,right=right[i],neutral=v[i,0],designated_first=a[i,0],
                     designated_last=a[i,1],wrong_name_answer=z[i],margin_first=b[i,0],margin_last=b[i,1]))
    for variant,f,h in [('last',0,1),('earlier',3,4),('quote',6,7),('mention',0,2)]:
        mask=np.ones(count,bool);out=[];r={}
        for s,(v,m) in d.items():
            a=v[ix,1+2*f+bad];b=v[ix,1+2*h+bad]
            mask&=(a!=0)&(b!=0)&(v[:,0]==right)
            out.append((a!=right).astype(float)-(b!=right))
            r[s]=(a,b)
        metrics={}
        for s,(a,b) in r.items():
            metrics[s+'_self']=(mask&(a!=right)).sum()
            metrics[s+'_other']=(mask&(b!=right)).sum()
        x,y=(a*mask for a in out)
        summary=stats(x-y)
        passes=mask.sum()>=28 and x.mean()>0 and y.mean()<0 and summary['estimate']>.40 and summary['low']>0
        panels.append(dict(variant=variant,comparable=mask.sum(),**metrics,q_gap=x.mean(),t_gap=y.mean(),
                       **summary,passes=int(passes)))
    save('matrix_audit',audit);save('matrix_cells',each);save('matrix_stats',panels);save('matrix_scores',scores)
    print(audit,panels,flush=True)
if __name__=='__main__':main()
