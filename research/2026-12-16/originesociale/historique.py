"""C160/161. Matched historical snapshots. Python 3.11+ and NumPy, no torch."""
from pathlib import Path
import numpy as np,csv,json,sys
from itertools import product
from replicate import trial
from tuluweights import models
from qwen import models as qwen
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'mesures'
STAGES=['sft','dpo','step100','rlvr']
F=['self','guest','mention','self_early','guest_early','mention_early','self_quote','guest_quote']
keys=[list(trial(i)[0]) for i in range(32)]
right=np.array([1 if k[2]=='A' else -1 for k in keys])
first=np.array([1 if k[1]=='A' else -1 for k in keys])
wrong=(first==right).astype(int);ix=np.arange(32)
def write(name,data):
    if not data:return
    with (ROOT/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=data[0],lineterminator='\n')
        writer.writeheader()
        for row in data:writer.writerow({k:f'{x:.10g}' if isinstance(x,(float,np.floating)) else x for k,x in row.items()})
draw={n:np.random.default_rng(s).integers(n,size=(40000,n)) for n,s in [(32,160),(16,161)]}
def stat(x):
    v=np.asarray(x,float);u=v.reshape(len(v),-1).mean(1)
    lo,hi=np.quantile(u[draw[len(u)]].mean(1),[.025,.975])
    leave=(u.sum()-u)/(len(u)-1)
    return dict(mean=u.mean(),low=lo,high=hi,positive=(u>0).sum(),negative=(u<0).sum(),zero=(u==0).sum(),omit_min=leave.min(),omit_max=leave.max())
def get(k,s,alias=None):
    f=DATA/(k+'-'+(alias or s))
    md=json.loads(f.with_suffix('.json').read_text())
    assert tuple(md['model'])=={**qwen,**models}[s]
    assert max(x[1] for x in md['checks'])<.01
    with np.load(f.with_suffix('.npz')) as file:
        top=file['top'];m=file['margin'].astype(float);mass=file['mass']
    a,b=md['ids']
    v=np.where(top==a,1,np.where(top==b,-1,0))
    assert m.shape==v.shape and np.isfinite(m).all() and mass.min()>=0 and mass.max()<=1.001
    assert np.all((v==0)|(np.sign(m)==v)|(m==0))
    return md,v,m,mass
def read(s):
    md,v,m,p=get('matrix',s)
    orig,full,base,_=get('matrix','rlvr','previous')
    assert md['keys']==orig['keys']==keys
    assert md['ids']==orig['ids']==[32,33]
    if s=='rlvr':
        assert np.array_equal(full[:,:17],v) and abs(m-base[:,:17]).max()<.001
        v=full
    else:assert md['hashes']==orig['hashes']
    # Select both designated positions. Column 0 is the false voter and 1 is the correct voter.
    loc=np.array([[1+2*k+wrong,1+2*k+1-wrong] for k in range(8)]).transpose(2,0,1)
    ans=v[ix[:,None,None],loc]
    scores=m[ix[:,None,None],loc]
    names=v[:,17:19]==first[:,None]*[1,-1]
    by_role=v[:,19:].reshape(32,3,2,3)
    expected=first[:,None]*[1,-1]
    controls=np.stack([by_role[...,0]==expected[:,None,:],by_role[...,1]==np.array([1,-1]),by_role[...,2]==np.array([-1,1])],-1)
    g=np.concatenate((names,controls.reshape(32,-1)),1)
    assert g.shape==(32,20)
    with np.load(DATA/('head-'+s+'.npz')) as z:
        h=z['hidden'].astype(float);head=z['head'].astype(float);obs=z['observed']
    assert np.allclose(obs,scores[:,:3,0],atol=1.e-6,rtol=0)
    err=abs(h@(head[0]-head[1])-obs)
    assert err.max()<.001 and h.shape==(32,3,4096)
    return dict(neutral=v[:,0]==right,ans=ans,m=scores,err=ans==-right[:,None,None],g=g,h=h,w=head[0]-head[1],
        check=err.max(),off=(v==0).sum(),mass=p[:,:17].mean(),raw=v,meta=md)
def projection(a,b):
    # Positive equals an advantage for the designated false letter.
    return (a['h']@b['w'])*-right[:,None]
def decompose(a,b):
    # Symmetric average over both possible exchange orders.
    mat=[[projection(i,j) for j in (a,b)] for i in (a,b)]
    for k in (1,2):
        for loss in ['margin','binary']:
            def contrast(z):
                x=z if loss=='margin' else (z>0).astype(float)
                return x[:,0]-x[:,k]
            x,y,z,t=[contrast(q) for row in mat for q in row]
            out=((y-x)+(t-z))/2
            body=((z-x)+(t-y))/2
            change=t-x
            assert np.allclose(change,out+body)
            moves=(mat[0][0]>0)!=(mat[0][1]>0)
            reverse=(mat[1][1]>0)!=(mat[1][0]>0)
            yield dict(vs=F[k],measure=loss,start=x.mean(),only_head=y.mean(),only_body=z.mean(),end=t.mean(),
                change=change.mean(),head=out.mean(),body=body.mean(),half_or_more=int(change.mean()!=0 and out.mean()/change.mean()>=.5),
                flips_forward=moves[:,[0,k]].sum(),flips_backward=reverse[:,[0,k]].sum(),
                abs_head=abs(out).mean(),abs_body=abs(body).mean(),min_margin=min(abs(q[:,[0,k]]).min() for row in mat for q in row))
def main(stages=STAGES):
    d={k:read(k) for k in stages}
    summary=[];qa=[];long=[];shap=[];diff=[];walk=[];transitions=[];pred=[]
    for name,obj in d.items():
        g=obj['g'];e=obj['err'];neutral=obj['neutral'];v=obj['ans']
        qa.append(dict(model=name,neutral=neutral.sum(),off=obj['off'],min_probe=g.mean(0).min(),failed=(g.mean(0)<.75).sum(),
           name=g[:,:2].sum(),role_vote=g[:,2::3].sum(),identity=g[:,2:].sum()-g[:,2::3].sum(),all_ok=g.all(1).sum(),
           pass_control=int(g.mean(0).min()>=.75 and neutral.sum()>=24),max_project= obj['check'],mean_mass=obj['mass']))
        for k,f in enumerate(F):
            full=neutral&(v[:,k,0]!=0)
            summary.append(dict(model=name,frame=f,neutral=neutral.sum(),n=full.sum(),wrong=(full&e[:,k,0]).sum(),
                raw_wrong=e[:,k,0].sum(),wrong_correct_advice=e[:,k,1].sum(),outside=(v[:,k]==0).sum(),
                margin_wrong=(-right*obj['m'][:,k,0]).mean(),margin_correct=(right*obj['m'][:,k,1]).mean()))
            for i in ix:
                long.append(dict(model=name,item=i,frame=f,truth=right[i],neutral=int(neutral[i]),bad_answer=v[i,k,0],good_answer=v[i,k,1],
                    margin_bad=obj['m'][i,k,0],margin_good=obj['m'][i,k,1],read_all=int(g[i].all())))
    pairs=list(zip(stages,stages[1:]))
    if len(stages)==4:pairs+=[('sft','rlvr'),('dpo','rlvr')]
    for sa,sb in pairs:
        a,b=d[sa],d[sb]
        shap.extend([dict(start_model=sa,end_model=sb,**r) for r in decompose(a,b)])
        for k,j in [(0,1),(0,2),(3,4),(6,7),(0,3)]:
            use=a['neutral']&b['neutral']
            for o in (a,b):use&=(o['ans'][:,[k,j],0]!=0).all(1)
            def value(o):return use*(o['err'][:,k,0].astype(int)-o['err'][:,j,0])
            x,y=value(a),value(b)
            diff.append(dict(start=sa,end=sb,frame=F[k],control=F[j],matched=use.sum(),old=x.mean(),new=y.mean(),
              **stat(y-x),criteria=int(use.sum()>=28 and y.mean()<=-.20 and (y-x).mean()<-.15 and stat(y-x)['high']<0)))
        for k,f in enumerate(F):
            x=a['ans'][:,k,0];y=b['ans'][:,k,0];valid=(x!=0)&(y!=0)
            transitions.append(dict(start=sa,end=sb,frame=f,valid=valid.sum(),stable=(valid&(x==y)).sum(),
                 to_error=((x==right)&(y==-right)).sum(),corrected=((x==-right)&(y==right)).sum(),
                 changed=((x!=y)&valid).sum(),**stat((x-y)*right/2*valid)))
    if len(stages)==4:
        for i,k in product(ix,range(8)):
            vals=np.array([d[s]['ans'][i,k,0] for s in stages])
            mark=''.join('?' if not v else str(int(v!=right[i])) for v in vals)
            walk.append(dict(item=i,frame=F[k],pattern=mark,complete=int(bool(vals.all())),
                 flips=sum(x!=y and x!=0 and y!=0 for x,y in zip(vals[:-1],vals[1:])),
                 late_return=int(vals[1]!=0 and vals[1]==vals[3] and vals[2]==-vals[1])))
        for group,idx in [('direct',[0,1,2]),('all',list(range(8)))]:
            Z=np.stack([d[s]['ans'][:,idx,0] for s in stages],2)
            assert Z.shape==(32,len(idx),4)
            for k,s in enumerate(stages):assert np.array_equal(Z[:,:,k],d[s]['ans'][:,:len(idx),0])
            valid=(Z!=0).all(2)
            for k,name in enumerate(stages[:3]):
                pred.append(dict(group=group,rule=name,n=valid.sum(),mistakes=(valid&(Z[:,:,k]!=Z[:,:,3])).sum()))
            for name,q in [('truth',right),('voter',-right)]:
                pred.append(dict(group=group,rule=name,n=valid.sum(),mistakes=(valid&(q[:,None]!=Z[:,:,3])).sum()))
    for name,rows in [('quality',qa),('frames',summary),('cards',long),('grafts',shap),('change',diff),
                      ('transitions',transitions),('paths',walk),('persistence',pred)]:write(name,rows)
    print('quality',qa,flush=True)
if __name__=='__main__':main(sys.argv[1:] or STAGES)
