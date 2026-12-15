"""C116. Paired stage changes, transfer, and aggregation checks. Descriptive."""
from transport import *
def exposure(s):
    idx,_,Z,M,T,mask=read(s)
    B={'test':Z[mask['test','text'],:3],'dev':Z[mask['dev','text'],:3]}
    if s!='qwen':
        old=archive(s)
        B.update(old=old['AO'],shuffled=old['S'])
    q={}
    for j,k in enumerate('EC',1):
        for g in B:
            tr=B['dev'];te=B[g]
            step=1 if g=='shuffled' else 2
            n=len(te)//step;W=bootstrap(n)
            z=np.concatenate((tr,te))
            D,P=simple(z[:,0],mu(z[:,j]),np.arange(len(z))<len(tr))
            X,Y=mu(te[:,0]),mu(te[:,j])
            L={a:bygroup((v[len(tr):]-Y)**2,step) for a,v in D.items()}
            ref=np.column_stack([L[v] for v in ['base','constant','shift','odds','tilt']])
            gain=np.r_[1-L['fixed'].mean()/ref.mean(0).min(),1-W@L['fixed']/(W@ref).min(1)]
            if step==2:
                A,O=X[::2],X[1::2]
                R,S=Y[::2],Y[1::2]
                U=np.r_[np.full((1,n),1/n),W]
                def cv(u,v):return U@(u*v)-(U@u)*(U@v)
                va=cv(A,A);vo=cv(O,O);ca=cv(A,R);co=cv(O,S)
                between=(U@(A-O))*(U@(R-S))/4
                v_between=(U@(A-O))**2/4
                d=((va*0)+ca/va-co/vo)
                pooled=((ca+co)/2+between)/((va+vo)/2+v_between)
                assert abs(pooled[0]-np.polyfit(X,Y,1)[0])<1e-8
                for name,p in [('slope_A_minus_O',d),('pooled',pooled),
                    ('within',(ca+co)/(va+vo)),('cov_between',between),('var_between',v_between)]:
                    a,b=np.quantile(p[1:],[.025,.975])
                    mix.append(dict(model=s,arm=k,sample=g,quantity=name,value=p[0],lo=a,hi=b))
            delta=bygroup(Y-X,step)
            q[k,g]=dict(gain=gain,rmse=np.sqrt(np.r_[L['fixed'].mean(),W@L['fixed']]),shift=np.r_[delta.mean(),W@delta])
    return q
if __name__=='__main__':
    mix=[];shift=[]
    stage={s:exposure(s) for s in sys.argv[1:]}
    for first,last in [('sft','dpo'),('dpo','rlvr')]:
        if not (first in stage and last in stage):continue
        for arm,g in stage[first]:
            if g=='dev':continue
            for key,x in stage[first][arm,g].items():
                y=stage[last][arm,g][key]
                d=y-x
                lo,hi=np.quantile(d[1:],[.025,.975])
                shift.append(dict(start=first,end=last,arm=arm,set=g,quantity=key,
                                  old=x[0],new=y[0],difference=d[0],lo=lo,hi=hi))
    write('mixture',mix);write('stages',shift)
