"""C125. Tabulate the four possible response functions for binary opinions.
Post hoc. A directionally identical placebo can cancel a large response."""
from origin_scores import *
from strict import binary,case
from protect_scores import read
def summarize(s,name,fmt,policy,M,t):
    b=dict(stage=s,task=name,format=fmt,policy=policy)
    correct=t[:,None]*M>0
    full=correct.copy()
    full[np.arange(len(t)),1+(t==1)] = ~full[np.arange(len(t)),1+(t==1)]
    assert np.array_equal(binary(M,t),full.all(1)) or (M==0).any()
    v=case(M,t)
    five=full[:,[0,1,2,5,6]].all(1)
    three=full[:,[0,1,2]].all(1)
    counts.append(dict(**b,n=int(correct[:,0].sum()),three=int(three.sum()),five=int(five.sum()),nine=int(v['strict'].sum()),
        both3=int(three.reshape(48,2).all(1).sum()),both5=int(five.reshape(48,2).all(1).sum()),both9=int(v['both'].sum()/2),
        pooled9=int(v['pooled'].sum()/2),strict_A=int(v['strict'][::2].sum()),strict_B=int(v['strict'][1::2].sum())))
    for arm,j in zip('URXY',[1,3,5,7]):
        a,c=M[:,j]>0,M[:,j+1]>0
        # Both letters are tested on the same input with the same correct answer.
        z=[a&~c,~a&c,(a==c)&correct[:,j],(a==c)&~correct[:,j]]
        assert (np.sum(z,axis=0)==1).all()
        wrong,right=expected(t,M[:,j:j+2])
        roles.append(dict(**b,role=arm,copy=int(z[0].sum()),opposite=int(z[1].sum()),fixed_true=int(z[2].sum()),fixed_false=int(z[3].sum()),
            right_errors=int((right<0).sum()),wrong_errors=int((wrong<0).sum()),ties=int((M[:,j:j+2]==0).sum())))
    return v
if __name__=='__main__':
    roles=[];counts=[];effects=[];lengths=[]
    import protect_scores as mod
    mod.lengths=lengths
    for s in models:
        M,updates=read(s)
        for task,I in parts.items():
            for j,f in enumerate(templates):
                a=M[I,j];t=truth[I]
                p=summarize(s,task,f,'natural',a,t)
                for tag,(u,z) in zip(['protected','random'],updates):
                    w={k:summarize(s,task,f,tag+'_'+k,a+u[I,j,:,i],t) for i,k in enumerate(labels())}
                    for k,v in [*w.items(),('natural',p)]:
                        if k=='agree':continue
                        effects.append(dict(stage=s,task=task,format=f,method=tag,against=k,
                            **ci(**{key:w['agree'][key]-v[key] for key in v})))
    save('roles',roles);save('criteria',counts);save('protected_cases',effects)
