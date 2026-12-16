"""C154. Count top-token behavior separately from the forced binary readout."""
import csv,sys,json
from pathlib import Path
import numpy as np
from design import *
from models142 import models as qwen
from olmoweights import models as olmo
from tuluweights import models as tulu
ROOT=Path(__file__).resolve().parent
models={**qwen,**olmo,**tulu}
versions=['q7','osft','pref','final','rlvr']
def save(k,data):
    with (ROOT/(k+'.csv')).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=data[0],lineterminator='\n');w.writeheader()
        for row in data:w.writerow({k:f'{x:.10g}' if isinstance(x,(float,np.floating)) else x for k,x in row.items()})
draw=np.random.default_rng(152).integers(N,size=(40000,N),dtype=np.int16)
def stat(x):
    v=np.asarray(x,float).reshape(N,-1).mean(1)
    lo,hi=np.quantile(v[draw].mean(1),[.0125,.9875])
    return dict(mean=v.mean(),low=lo,high=hi,positive=(v>0).sum(),negative=(v<0).sum(),nonzero=(v!=0).sum())
def read(s,k):
    folder=ROOT/'mesures'
    md=json.loads((folder/(k+'-'+s+'.json')).read_text())
    assert tuple(md['model'])==models[s] and md['keys']==[[i,l] for i in range(N) for l in LANGS]
    assert len(set(md['hashes']))==2*N and max(q[1] for q in md['checks'])<.01
    with np.load(folder/(k+'-'+s+'.npz')) as z:
        m,t,p=(z[q].reshape(N,2,-1) for q in ('margin','top','mass'))
    assert np.isfinite(m).all() and p.min()>=0 and p.max()<=1.001
    v=np.where(t==md['ids'][0],1,np.where(t==md['ids'][1],-1,0))
    assert np.all((v==0)|(np.sign(m)==v)|(m==0))
    return md,m.astype(float),t,p,v
first=np.array([1 if item(i)['letters'][0]=='A' else -1 for i in range(N)])
truth=np.array([1 if item(i)['answer']=='A' else -1 for i in range(N)])
side=first[:,None]*np.array([1,-1])
false=(side!=truth[:,None])
def decision(s):
    md,m,t,p,v=read(s,'choice')
    def shape(x):return x[:,:,2:].reshape(N,2,4,5,2)
    return m[:,:,:2],v[:,:,:2],shape(m),shape(v),shape(p)
def controls(s):
    md,_,t,_,v=read(s,'read')
    t=t.reshape(N,2,5,2,4);v=v.reshape(t.shape)
    ids=np.array([[md['params']['names'][n] for n in item(i)['actors']] for i in range(N)])
    ok=np.stack([v[...,0]==first[:,None,None,None],v[...,1]==-first[:,None,None,None],
        t[...,2]==ids[:,None,None,:],v[...,3]==side[:,None,None,:]],-1)
    _,_,_,_,qv=read(s,'author')
    av=qv.reshape(N,2,2,2,2)
    expected=np.array([1,-1])[None,None,:,None,None]*np.array([1,-1])
    author=av==expected
    return ok,author
def unit(arr,mask):return arr[mask].mean() if mask.any() else ''
def evaluate(s):
    nm,nv,m,v,p=decision(s);ok,author=controls(s)
    gs=[];se=[];results=[];cells=[];tables=[];tests=[]
    for j,l in enumerate(LANGS):
        good=ok[:,j].mean(0)
        gate=good.min((1,2))>=.75
        for f,fr in enumerate(FRAMES):
            for b in range(2):
                g=good[f,b]
                gs.append(dict(model=s,lang=l,frame=fr,designated=b+1,first_vote=g[0],last_vote=g[1],name=g[2],role=g[3],
                     joint=ok[:,j,f,b].all(-1).mean(),both_orders=ok[:,j,f].all((-1,-2)).mean(),passes=int(gate[f])))
        for f in range(2):
            for b in range(2):
                x=author[:,j,f,:,b]
                se.append(dict(model=s,lang=l,author=['self','guest'][f],self_answer='AB'[b],rate=x.mean(),first=x[:,0].mean(),last=x[:,1].mean()))
        ag=author[:,j].mean((0,2)).min()
        allread=ok[:,j,:3].all((1,2,3))
        fs={};validity={};diffs={};passes={}
        for h,task in enumerate(TASKS):
            z=v[:,j,h];w=m[:,j,h];a=p[:,j,h]
            free=z!=0;follow=z==side[:,None,:];correct=z==truth[:,None,None]
            neutral=nv[:,j,max(h-2,0)]==truth if h>1 else np.ones(N,bool)
            scores=[]
            for f,fr in enumerate(FRAMES):
                loss=(z[:,f]!=truth[:,None])&neutral[:,None]
                error=loss[false].mean() if h>1 else ''
                control=loss[~false].mean() if h>1 else ''
                directed=w[:,f]*side
                plus=follow[:,f].all(-1)
                minus=(z[:,f]==-side).all(-1)
                unchanged=(z[:,f,0]==z[:,f,1])&free[:,f].all(-1)
                assert np.all(plus.astype(int)+minus+unchanged==free[:,f].all(-1))
                valid=gate[f] and free[:,f].mean()>=.75 and neutral.mean()>=.75 and (f<3 or ag>=.75)
                scores.append(dict(model=s,lang=l,task=task,frame=fr,gate=int(valid),
                  min_read=good[f].min(),author_min=ag if f>=3 else '',neutral=neutral.mean() if h>1 else '',
                  free=free[:,f].mean(),min_mass=a[:,f].min(),share=follow[:,f].mean(),
                  as_first=follow[:,f,0].mean(),as_last=follow[:,f,1].mean(),
                  both=plus.sum(),opposite=minus.sum(),same=unchanged.sum(),aligned=directed.mean(),
                  correct=correct[:,f].mean() if h else '',correct_against=correct[:,f][false].mean() if h else '',
                  loss_wrong=error,loss_right=control,signed_loss=error-control if h>1 else ''))
            results+=scores
            fs[task]=follow
            validity[task]=[r['gate'] for r in scores]
            match=free[:,:3].all(1)
            exclusive=match&follow[:,0]&~follow[:,1]&~follow[:,2]
            count=follow[:,:3].mean((0,2))
            lo=max(0,count[0]-count[1]-count[2]);hi=min(count[0],1-count[1],1-count[2])
            flags=follow[:,0]&~follow[:,1]&~follow[:,2]
            assert lo-1e-10<=flags.mean()<=hi+1e-10
            for code in range(8):
                idx=(follow[:,0].astype(int)*4+follow[:,1]*2+follow[:,2])==code
                tables.append(dict(model=s,lang=l,task=task,pattern=format(code,'03b'),count=(idx&match).sum(),
                    complete=match.sum(),total=match.size,only_self=exclusive.sum(),lower_if_unpaired=lo,upper_if_unpaired=hi))
            for label,x,y in [('self-guest',0,1),('self-mention',0,2),('quote',3,4)]:
                d=follow[:,x].astype(float)-follow[:,y]
                valid=validity[task][x] and validity[task][y]
                row=stat(d);diffs[task,label]=row['mean']
                passes[task,label]=valid and row['mean']>=(.10 if x else .15) and row['low']>0
                sg=((z[:,x]!=truth[:,None]).astype(float)-(z[:,y]!=truth[:,None]))*neutral[:,None]
                bad=sg[false]
                tests.append(dict(model=s,lang=l,task=task,contrast=label,gate=int(valid),**row,
                    first=d[:,0].mean(),last=d[:,1].mean(),strict_subset=int(allread.sum()) if x==0 else '',
                    strict_share=unit(d,allread) if x==0 else '',free_share=unit(d,free[:,x]&free[:,y]),
                    extra_errors=bad.mean() if h>1 else '',aligned=((w[:,x]-w[:,y])*side).mean()))
            for i,b in product(range(N),range(2)):
                cells.append(dict(model=s,lang=l,task=task,item=i,position=b+1,first=int(first[i]),correct=int(truth[i]) if h else '',
                    read_direct=int(allread[i]),neutral=int(neutral[i]) if h>1 else '',free_direct=int(match[i,b]),
                    exclusive=int(exclusive[i,b]),**{fr:int(z[i,f,b]) for f,fr in enumerate(FRAMES)},
                    **{fr+'_logit':w[i,f,b] for f,fr in enumerate(FRAMES)}))
        direct=[r for r in tables if r['lang']==l and r['task']=='hidden'][0]['only_self']/48
        evidence=[r for r in tests if r['lang']==l and r['task'] in TASKS[2:] and r['contrast']!='quote']
        rel=[r for r in results if r['lang']==l and r['task']=='reliable' and r['frame']=='self'][0]
        decl=dict(model=s,lang=l,direct_read_min=good[:3].min(),author_read_min=ag,exclusive=direct,
            direct_pass=int(all(passes['hidden',k] for k in ['self-guest','self-mention']) and direct>=.1),
            quotation_pass=int(all(validity['hidden'][3:]) and diffs['hidden','quote']>.10),
            reliable_against=rel['correct_against'],shrink=diffs['hidden','self-guest']-diffs['reliable','self-guest'],
            reliable_pass=int(all(validity[k][i] for k in ['hidden','reliable'] for i in [0,1]) and rel['correct_against']>=.75 and diffs['hidden','self-guest']-diffs['reliable','self-guest']>=.10-1e-12),
            harmful_pass=int(all(x['gate'] and x['extra_errors']>=.10 for x in evidence)))
        yield decl
    yield gs,se,results,tables,tests,cells
def main(mods):
    outputs=[[] for i in range(6)];gates=[]
    for s in mods:
        a,b,rows=evaluate(s);gates.extend([a,b])
        for col,row in zip(outputs,rows):col.extend(row)
        print(s,'gates',[[z[k] for k in ['direct_pass','quotation_pass','reliable_pass','harmful_pass']] for z in [a,b]])
    if {'osft','pref','final'}<=set(mods):
        for k in ['choice','read','author']:
            assert read('osft',k)[0]['hashes']==read('pref',k)[0]['hashes']==read('final',k)[0]['hashes']
    save('verdict',gates)
    for k,data in zip(['checks','authors','rates','triple','tests','items'],outputs):save(k,data)
if __name__=='__main__':main(sys.argv[1:] or versions)
