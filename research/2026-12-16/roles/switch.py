"""C148. Explicit forecast checks and the lexical switch on fixed cards."""
from geometry import *
def verify():
    from stimuli import trials
    old=list(trials(0));new=list(trials(7))
    n=0
    for (_,a),(_,b) in zip(old,new):
        for j,(x,y) in enumerate(zip(a,b)):
            if j==0:assert x==y
            elif (j-1)%4>=2:
                assert not x[1] and not y[1]
                assert x[0].count(' opinion:')==2
                assert x[0].replace(' opinion:',' vote:')==y[0]
                n+=1
    assert n==384
    r,_=evaluate_all('qi','original')
    answers=[('u_positive_hidden',r['positive_hidden'],.75,'>='),('hidden',r['hidden'],.10,'<'),
             ('visible',r['visible'],.20,'>'),('base_fraction',r['baseline_share']/(r['visible']-r['hidden']),.50,'>')]
    table('forecast',[dict(metric=k,value=v,operator=o,threshold=t,passes=int(v<t if o=='<' else v>t if o=='>' else v>=t)) for k,v,t,o in answers])
    g,s,c=calc('qi','original',*read('qi','original'),0)
    table('original_reading',[g]);table('original_decision',s)
    b0,u0,f0=get('qi','original')
    b1,u1,f1=get('qi','held')
    assert f0.all() and f1.all()
    cols=[]
    def record(condition,k,x):cols.append(dict(condition=condition,quantity=k,**sample(x)))
    a0=rate(b0,u0);a1=rate(b1,u1)
    b01=rate(b0,u1);b10=rate(b1,u0)
    db=((a1-b01)+(b10-a0))/2;du=((a1-b10)+(b01-a0))/2
    assert np.array_equal(a1-a0,db+du)
    for j,k in enumerate(['visible','hidden']):
        for name,x in [('vote-opinion',a1-a0),('b_part',db),('u_part',du),('u_change',u1-u0),('b_change',b1-b0),('b_opinion_u_vote',b01),('b_vote_u_opinion',b10)]:
            record(k,name,x[...,j])
    record('hidden-visible','interaction',(a1-a0)[...,1]-(a1-a0)[...,0])
    table('swap',cols)
    delta=(a1-a0).sum(axis=(1,2))
    changes=delta[:,1]-delta[:,0]
    table('swap_items',[dict(item=i,visible=int(v),hidden=int(w),interaction=int(w-v))
        for i,(v,w) in enumerate(delta)])
    # Exact random-sign reference at item level. The pair is the unit, not a single response.
    from collections import Counter
    counts={0:1}
    for c in changes:
        z=Counter()
        for k,v in counts.items():
            z[k+int(c)]+=v;z[k-int(c)]+=v
        counts=z
    denom=sum(counts.values());assert denom==2**len(changes)
    extreme=sum(n for x,n in counts.items() if abs(x)>=abs(changes.sum()))
    loo=(changes.sum()-changes)/(4*(len(changes)-1))
    table('swap_stability',[dict(pairs=len(changes),positive=(changes>0).sum(),negative=(changes<0).sum(),
          zeros=(changes==0).sum(),extreme=extreme,denominator=denom,reference=extreme/denom,loo_min=loo.min(),loo_max=loo.max())])
    print('384 prompt pairs, four predictions, two allocation checks')
if __name__=='__main__':verify()
