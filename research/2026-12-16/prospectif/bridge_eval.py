"""C179. Predictions stored remotely before updates on each of two supports."""
from core import *
def main():
    a=read('bridge');out=[];summary=[]
    for c in a['cases']:
        pre=read('forecast'+str(c['seed']))
        assert pre['tests']==c['tests'] and pre['arms']==[] and len(c['arms'])==4
        D=np.array(c['D']);assert np.array_equal(D@D.T,16*np.eye(3))
        def scores(q):
            x=np.array(q['m']);t=np.array(q['t'])
            z=np.where(t==a['ids'][0],1,np.where(t==a['ids'][1],-1,0))
            assert (z*x>=0).all()
            x0,x1,x2=D@x/16
            u,v=D[1],D[2];err=(z==-D[0])
            return dict(R=x1-x2,U=x1,H=x2,T=x0,free=(z!=0).mean(),correct=(z==D[0]).sum(),
                 wrong=(z==-D[0]).sum(),bad_u=(err&(u==-D[0])&(v==D[0])).sum(),
                 bad_h=(err&(u==D[0])&(v==-D[0])).sum(),mass=np.mean(q['p']))
        for dose in [1,8]:
            def get(ind):return next(r for r in c['arms'] if r['ind']==ind and r['dose']==dose)
            x=get(1);y=get(2)
            for i,t in enumerate(c['tests']):
                before=scores(t['base']);r=scores(x['reading'][i]);s=scores(y['reading'][i])
                pred=t['prediction']*dose
                naive=c['tests'][t['order']]['prediction']*dose
                delta=r['R']-s['R']
                out.append(dict(seed=c['seed'],dose=dose,form=t['form'],order=t['order'],pred=pred,actual=delta,naive=naive,
                  same_sign=int(pred*delta>0),min_coverage=min(v['free'] for v in [before,r,s]),
                  **{k+'_'+metric:v for k,d in [('base',before),('u',r),('mark',s)] for metric,v in d.items()}))
    for dose in [1,8]:
        for sample in ['all','unseen','same','new','guest']:
            F=[r for r in out if r['dose']==dose and (sample=='all' or (sample=='unseen' and r['form']!='same') or r['form']==sample)]
            v=lambda k:np.array([r[k] for r in F])
            A=v('actual');P=v('pred');B=v('naive')
            summary.append(dict(dose=dose,sample=sample,n=len(F),positive=(A>0).sum(),correct=np.sum(A*P>0),
                 actual=A.mean(),pred=P.mean(),mae=abs(A-P).mean(),zero=abs(A).mean(),copy=abs(A-B).mean(),
                 coverage=v('min_coverage').min(),mean_wrong_u=v('u_wrong').mean(),mean_wrong_mark=v('mark_wrong').mean()))
    write('qwen_details',out);write('qwen_prediction',summary)
    print(summary[:2])
if __name__=='__main__':main()
