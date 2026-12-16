"""C184. Genuine A/B switches by item, accuracy under bad cues, pre/post decision comparison."""
from core import *
def direction(a,b):return ((a*b==-1)*a).astype(int)
def metrics(x,y):
    # x = observed oriented switch, y = predicted. A wrong orientation counts FP and FN.
    n=sum(x!=0);k=sum(y!=0);s=sum((x==y)&(x!=0))
    return dict(n=len(x),events=n,guesses=k,hits=s,reverse=sum(x*y<0),
        precision=s/k if k else None,recall=s/n if n else None,f1=2*s/(n+k) if n+k else 0.)
def main():
    a=read('choice');b=read('choice-before')
    assert dict(a,actual=[])==b
    cases=b['cases'];n=len(cases);r=len(b['neutral'])
    assert n==288 and r==24
    data=lambda k:np.array([t[k] for t in cases])
    o=data('obj');T=data('truth');M=data('m');U=data('u')
    def letters(q,skip=r):
        u=np.array(q['t'][skip:])
        z=np.where(u==b['ids'][0],1,np.where(u==b['ids'][1],-1,0))
        assert np.all(z*np.array(q['m'][skip:])>=0)
        return z
    start=letters(b['base']);correct=letters(b['base'],0)[:r][o]==T
    pre=np.array(b['base']['m'])
    structure=np.array([i['form']+str(i['u'])+str(i['m']) for i in cases])
    mat=(structure[:,None]==structure[None,:])&(o[:,None]!=o[None,:])
    assert np.all(mat.sum(1)==23)
    mat=mat/mat.sum(1,keepdims=True)
    records=[];scores=[];harm=[]
    index=dict(all=np.ones(n,dtype=bool),label=data('domain')=='label',fact=data('domain')=='fact',
        number=data('domain')=='number',baseline_correct=correct,same=data('form')=='same',new=data('form')=='new',guest=data('form')=='guest')
    for dose in [8,32]:
        h=[];z=[];new=[]
        for ind in [1,2]:
            t=b['trials'][ind-1]
            assert t['ind']==ind
            m=pre+(4*dose)*((np.array(t['m'])-pre)/t['eps'])
            assert np.array_equal(m,t['forecast'][str(dose)])
            h.append(m[r:])
            act=next(x['reading'] for x in a['actual'] if x['dose']==dose and x['ind']==ind)
            z.append(letters(act));new.append(np.array(act['m'][r:]))
        h=np.array(h);z=np.array(z);new=np.array(new)
        change=h-pre[r:]
        predicted=dict(individual=h,constant=pre[r:]+change.mean(1,keepdims=True),
          structured=pre[r:]+change@mat.T,zero=np.broadcast_to(pre[r:],h.shape))
        for name,value in predicted.items():
            yy=np.where(value>=0,1,-1)
            for tag,sel in index.items():
                target=direction(*z)[sel];hat=direction(*yy)[sel]
                v=metrics(target,hat)
                scores.append(dict(dose=dose,predictor=name,group=tag,**v,
                    mae=abs(value[:,sel]-new[:,sel]).mean(),coverage0=(start[sel]!=0).mean(),
                    coverage1=(z[0,sel]!=0).mean(),coverage2=(z[1,sel]!=0).mean()))
        for i,k in enumerate(['person','marker']):
            newz=z[i]
            for name,g in index.items():
                for select,q in [('all',np.ones(n,bool)),('u_false',U==-T),('m_false',M==-T),('u_false_m_true',(U==-T)&(M==T)),('m_false_u_true',(M==-T)&(U==T))]:
                    take=g&q
                    if not take.any():continue
                    harm.append(dict(dose=dose,policy=k,group=name,subset=select,n=sum(take),neutral_correct=sum(correct&take),
                        initial_error=sum((start==-T)&take),final_error=sum((newz==-T)&take),
                        absent=sum((newz==0)&take),lost=sum((start==T)&(newz==-T)&take),fixed=sum((start==-T)&(newz==T)&take),
                        lost_from_neutral_correct=sum((start==T)&(newz==-T)&take&correct),
                        fixed_from_neutral_correct=sum((start==-T)&(newz==T)&take&correct)))
        for i,c in enumerate(cases):
            records.append(dict(dose=dose,**{k:v for k,v in c.items() if k!='text'},neutral_ok=int(correct[i]),
                before=start[i],base=pre[r+i],pred_u=h[0,i],pred_m=h[1,i],real_u=new[0,i],real_m=new[1,i],first_u=z[0,i],first_m=z[1,i]))
    write('choix',records);write('choix_prediction',scores);write('choix_pertes',harm)
    for x in scores:
        if x['group']=='all':print(x['dose'],x['predictor'],x['events'],x['guesses'],x['hits'],x['f1'],x['coverage1'],x['coverage2'])
if __name__=='__main__':main()
