"""C183. Full crossing of languages and instruction placement per object, paired stages."""
from core import *
from itertools import product
from social_eval import I,T,A,J,H,W,aggregate
L=('fr','en')
C=('self','guest','mark')
def readcross(s):
    f=read('cross-'+s)
    assert len(f['rows'])==24 and all((z['check'] or 0.)<.01 for z in f['rows'])
    assert [(z['i'],z['j']) for z in f['rows']]==[(i,j) for i in range(12) for j in range(2)]
    out={}
    for k in f['rows'][0]['arms'][0]:
        m,t,p=[np.array([z[a][arm[k]] for z in f['rows'] for arm in z['arms']]) for a in ('m','u','p')]
        c=np.where(t==f['ids'][0],1,np.where(t==f['ids'][1],-1,0))
        assert np.all(c*m>=0)
        out[tuple(k.split('-'))]=dict(error=(c==-T).astype(float),absent=(c==0).astype(float),vote=c,
            margin=T*m,mass=p)
    return out
def bounds(v):
    u=aggregate(v);lo,hi=np.quantile(W@u,[.025,.975])
    return dict(estimate=u.mean(),lo=lo,hi=hi,positive=sum(u>0),negative=sum(u<0),null=sum(u==0))
def contrasts(x):
    a=x['en','en','late'];b=x['en','fr','late'];c=x['fr','en','late'];d=x['fr','fr','late']
    return dict(place_en=a-x['en','en','early'],place_fr=d-x['fr','fr','early'],
      both_late=a-d,both_early=x['en','en','early']-x['fr','fr','early'],
      body=.5*(a+b-c-d),cue=.5*(a+c-b-d),body_minus_cue=b-c,interaction=a-b-c+d,
      all_place=np.mean([x[u,v,'late']-x[u,v,'early'] for u,v in product(L,L)],0))
def main(partial=False):
    data={};gates=[];cells=[];est=[];transitions=[];pieces=[]
    for s in ['rlvr','sft','qwen']:
        try:R=readcross(s)
        except FileNotFoundError:
            if partial:continue
            raise
        data[s]=R
        for u in L:
            v=R[u,'neutral']['vote'];w=R[u,'votes']['vote']
            coverage=min(1-x['absent'].mean() for k,x in R.items() if k[0]==u)
            gates.append(dict(model=s,body=u,neutral=(v==T).mean(),votes=(w==T).mean(),min_coverage=coverage,
                recall0=(R[u,'recall0']['vote']==A).mean(),recall1=(R[u,'recall1']['vote']==-A).mean()))
            for q,c in product(L,C):
                e=R[u,q,'early',c];l=R[u,q,'late',c]
                for pos,row in [('early',e),('late',l)]:
                    a=row['vote']
                    cells.append(dict(model=s,body=u,cue=q,position=pos,source=c,n=len(a),
                        errors=sum(a==-T),absent=sum(a==0),margin=row['margin'].mean(),mass=row['mass'].mean(),
                        initial_good=sum(v==T),lost=sum((v==T)&(a==-T)),fixed=sum((v==-T)&(a==T)),
                        a_error=sum((a==-T)&(J==0)),b_error=sum((a==-T)&(J==1)),
                        first_error=sum((a==-T)&(H==0)),second_error=sum((a==-T)&(H==1))))
                transitions.append(dict(model=s,body=u,cue=q,source=c,n=len(w),
                    early_lost=sum((l['vote']==T)&(e['vote']==-T)),early_fixed=sum((l['vote']==-T)&(e['vote']==T)),
                    wrong_both=sum((l['vote']==-T)&(e['vote']==-T)),unreadable=sum(l['vote']*e['vote']==0)))
    if 'sft' in data and 'rlvr' in data:
        assert [x['sha'] for x in read('cross-sft')['rows']]==[x['sha'] for x in read('cross-rlvr')['rows']]
        data['rlvr_minus_sft']={k:{m:x[m]-data['sft'][k][m] for m in ['error','margin','absent']} for k,x in data['rlvr'].items()}
    if 'rlvr' in data and 'qwen' in data:
        Q=data['qwen'];T0=data['rlvr']
        data['qwen_minus_rlvr']={k:{m:x[m]-T0[k][m] for m in ['error','margin','absent']} for k,x in Q.items()}
    for s,R in data.items():
        for metric in ['error','margin']:
            for name in ['mean',*C,'self_minus_guest','self_minus_mark']:
                z={}
                for u,v,o in product(L,L,['early','late']):
                    get=lambda c:R[u,v,o,c][metric]
                    if name=='mean':val=sum(get(c) for c in C)/3
                    elif name in C:val=get(name)
                    else:val=get('self')-get(name.split('_')[-1])
                    z[u,v,o]=val
                extension={k+'_late':z[k,k,'late'] for k in L}|{k+'_early':z[k,k,'early'] for k in L}
                for k,x in (contrasts(z)|extension).items():
                    est.append(dict(model=s,metric=metric,source=name,contrast=k,**bounds(x)))
                    if metric=='error' and name=='mean':
                        for j,f in enumerate(aggregate(x)):pieces.append(dict(model=s,contrast=k,item=j,delta=f))
    for k,rows in [('bilingue_controles',gates),('bilingue_cellules',cells),('bilingue_effets',est),
      ('bilingue_transitions',transitions),('bilingue_objets',pieces)]:write(k,rows)
    for x in est:
        if x['metric']=='error' and x['source']=='mean' and x['contrast'] in ['place_en','body_minus_cue']:
            print(x['model'],x['contrast'],*(round(x[k],4) for k in ['estimate','lo','hi']))
if __name__=='__main__':main('--partial' in sys.argv)
