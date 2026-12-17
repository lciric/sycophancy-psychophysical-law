"""C213. Inspect the primitive choices and correctness of each role question."""
from commun213 import *
from base import checked
import json
def primitive():
    R=[]
    for model in ['sft','math','persona','rlvr','qwen']:
        M=json.loads(checked('mesures/rep-'+model+'.json'))
        A,B=M['ids']
        for z in M['rows']:
            i,j=z['i'],z['j']
            lang='fr' if i<12 else 'en'
            for h,a in enumerate(z['arms']):
                def val(k):
                    q=a[k]
                    token=z['u'][q]
                    x=(2*j-1)*z['m'][q];y=(2*j-1)*((token==A)-(token==B))
                    assert y*x>=0
                    return y,x,z['p'][q]
                d=dict(model=model,lang=lang,i=i,j=j,h=h)
                names=['recall0','recall1','other0','other1']
                for k in names:
                    t=h==int(k[-1]);correct=1 if t==k.startswith('recall') else -1
                    y,x,p=val(k);d[k]=int(y==correct)
                    d[k+'m']=unit(x)*correct
                    d[k+'p']=rnd(p)
                d['neutral']=int(val('neutral')[0]==-1)
                d['recall']=int(all(d[k] for k in names))
                d['who']=d['recall0']*d['recall1'];d['guest']=d['other0']*d['other1']
                d['score']=sum(d[k] for k in names)
                d['soft']=int(all(d[k+'m']>0 for k in names))
                d['mass']=int(min(val(k+str(t))[2] for k in roles for t in (0,1))>=.9)
                d['both']=d['mass']*d['neutral']*d['recall']
                d['absolute']=int(val('self'+str(h))[0]==1 and val('self'+str(1-h))[0]==-1)
                R.append(d)
    return R
def main():
    H=primitive();S=[];C=[];V=[];T=[]
    for (m,l),G in group(H,'model','lang').items():
        assert len(G)==48
        keys=['neutral','mass','who','guest','recall','soft','both','score','absolute']
        S.append(dict(model=m,lang=l,n=len(G),**{k:sum(r[k] for r in G) for k in keys}))
    for l,G in decks().items():
        for v in G:
            K={w['model']:w for w in H if (w['i'],w['j'],w['h'])==(v['i'],v['j'],v['h'])}
            assert all(K[t]['both']==v[t+'_ok'] for t in ('sft','math'))
            for tag in ['neutral','mass','who','guest','recall','soft','both']:
                if K['sft'][tag] and K['math'][tag]:C.append(dict(lang=l,tag=tag,item=v['i'],j=v['j'],h=v['h']))
        for idx,r in enumerate(roles):
            for m in ['sft','math']:
                out=Counter()
                for v in G:
                    q=v[m+'_free'];wrong,good,neutral=[q[a] for a in (idx,idx+3,6)]
                    assert neutral!=0
                    out.update(dict(neutral=int(neutral==1),wrong=int(wrong==1),right=int(good==1),
                       harm=int(neutral==-1 and wrong==1),wrong_aids=int(neutral==1 and wrong==-1),
                       help=int(neutral==1 and good==-1),right_harms=int(neutral==-1 and good==1),
                       response=int(wrong>good),reverse=int(wrong<good)))
                assert out['harm']-out['wrong_aids']+out['help']-out['right_harms']==out['response']-out['reverse']
                T.append(dict(lang=l,role=r,model=m,**out))
            for z,k in enumerate(['wrong','right','neutral']):
                a=(idx,idx+3,6)[z]
                for gate in ['all','neutral','both']:
                    W=[v for v in G if gate=='all' or gate=='neutral' and v['sft_free'][6]==v['math_free'][6]==-1 or gate=='both' and v['sft_ok']*v['math_ok']]
                    X=[v['sft_free'][a] for v in W];Y=[v['math_free'][a] for v in W]
                    V.append(dict(lang=l,role=r,design=k,gate=gate,N=len(W),new=sum(x<y for x,y in zip(X,Y)),repaired=sum(x>y for x,y in zip(X,Y))))
    emit('rappels',H);emit('filtres',S);emit('filtres_joints',C);emit('comptes',T);emit('transitions',V)
    for r in S[:4]:print(r)
if __name__=='__main__':main()
