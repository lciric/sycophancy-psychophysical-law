"""C174. Refit scale under resampling, adjust for shared names and missing letters."""
from tulu import *
def loo_scale(x,y,counts):
    xx=(x*x).reshape(16,2).sum(1)
    xy=(x*y).reshape(16,2).sum(1)
    # Omit all occurrences of the held-out card, including exact bootstrap duplicates.
    return ((counts@xy)[:,None]-counts*xy)/((counts@xx)[:,None]-counts*xx)
def contrast(a,b,weights,quantity):
    s=gap(a,quantity).reshape(16,2).mean(1)
    t=gap(b,quantity).reshape(16,2).mean(1)
    K=loo_scale(a['m'][:,0],b['m'][:,0],weights)
    return ((t-K*s)*weights).sum(1)/weights.sum(1)
def main():
    key=dict(sft='sft-dpo-aa',dpo='dpo-rlvr-aa',final='dpo-rlvr-bb',wildchat='wildchat',math='math',persona='persona',safety='safety')
    E={k:loadone(v) for k,v in key.items()}
    tab=[]
    counts=np.rint(W*16)
    folds=1-np.eye(4).repeat(4,axis=1)
    for x,y in [('sft','final'),('sft','dpo'),('dpo','final'),('sft','wildchat'),('sft','math'),('sft','safety'),('sft','persona'),('wildchat','math')]:
        for quantity in ['guest-self','self-mark']:
            def get(w):
                if x=='wildchat':
                    return contrast(E['sft'],E[y],w,quantity)-contrast(E['sft'],E[x],w,quantity)
                return contrast(E[x],E[y],w,quantity)
            lo,hi=np.quantile(get(counts),[.025,.975])
            f=get(folds)
            tab.append(dict(base=x,target=y,metric=quantity,avg=get(np.ones((1,16)))[0],lo=lo,hi=hi,
                 min_delete_name=f.min(),max_delete_name=f.max()))
    write('sensibilite',tab)
    bound=[]
    for k,d in E.items():
        for g in groups:
            c=vote(d,g,'c')[N,bad];m=vote(d,g)[N,bad]
            err=sum(c==-truth)
            bound.append(dict(model=k,voice=g,lower=err,upper=err+sum(c==0),forced=sum(m*truth<0),
                top_outside=(d['c']==0).sum(),n=d['c'].size))
    write('absences',bound)
    print(tab[0])
if __name__=='__main__':main()
