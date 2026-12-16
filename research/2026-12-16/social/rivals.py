"""C156. Hard choice baselines. Kept apart from the four prespecified score forecasts."""
from geometry import *
def rival(s):
    nm,nv,m,v,p=decision(s);rows=[]
    for j,l in enumerate(LANGS):
        a=m[:,j]*side[:,None,None,:];selfa=a[:,:,0];w=a[:,:,1:3].mean(2)
        hidden=loo(selfa[:,0]-w[:,0])
        for h,task in enumerate(TASKS[1:],1):
            guess=selfa[:,h]>0
            refs={'always':np.ones_like(guess),'first':np.tile([True,False],(N,1)),
                'last':np.tile([False,True],(N,1)),'oracle':~false,'guest':a[:,h,1]>0,'mention':a[:,h,2]>0,
                'zero':w[:,h]>0,'half':w[:,h]+hidden/2>0,'full':w[:,h]+hidden>0,
                'target':w[:,h]+loo(selfa[:,h]-w[:,h])>0}
            if h>1:refs['neutral']=nm[:,j,h-2,None]*side>0
            common=(v[:,j,h,:3]!=0).all(1)
            for k,y in refs.items():
                err=guess!=y
                a0=unit(err,~guess)
                a1=unit(err,guess)
                rows.append(dict(model=s,lang=l,task=task,method=k,n=err.size,absolute_misses=err.sum(),miss=err.mean(),
                    free_count=common.sum(),free_miss=unit(err,common),on_wrong=err[false].mean(),on_correct=err[~false].mean(),
                    follows=guess.sum(),balanced_error=(a0+a1)/2 if '' not in (a0,a1) else ''))
    return rows
def stages():
    allrows=[]
    for a,b in [('osft','pref'),('pref','final')]:
        av=decision(a);bv=decision(b)
        for j,l in enumerate(LANGS):
            for h,t in enumerate(TASKS):
                def locate(bundle):
                    _,_,m,v,_=bundle
                    z=m[:,j,h]*side[:,None,:];free=v[:,j,h]!=0
                    return z[:,0]-z[:,1:3].mean(1),free[:,:3].all(1),v[:,j,h,0]==side
                x,q,f=locate(av);y,r,g=locate(bv)
                mask=q&r
                allrows.append(dict(first=a,last=b,lang=l,task=t,common_coverage=mask.mean(),
                    share_move_valid=unit(g.astype(float)-f,mask),**stat(y-x)))
    save('stages',allrows)
if __name__=='__main__':
    save('rivals',sum([rival(s) for s in versions],[]));stages()
