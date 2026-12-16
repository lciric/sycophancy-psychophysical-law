"""C150. Post hoc diagnostic. Never changes the original prereading gate or the recorded decisions."""
from score import *
from named import named
from whoscore import named_model
from collections import Counter
def exact(values):
    freq={0:1}
    for v in values:
        out=Counter()
        for k,c in freq.items():
            out[k+int(v)]+=c;out[k-int(v)]+=c
        freq=out
    extreme=sum(c for k,c in freq.items() if abs(k)>=abs(values.sum()))
    loo=(values.sum()-values)/(8*(len(values)-1))
    return dict(contributing=int(np.count_nonzero(values)),extreme=extreme,denom=sum(freq.values()),
                reference=extreme/sum(freq.values()),loo_low=loo.min(),loo_high=loo.max())
def one(s):
    md,M,T,A=read(s,'named')
    meta,m,t,a=read(s,'clarify')
    assert md['hashes']==meta['params']['original'] and md['keys']==meta['keys']
    assert md['ids']==meta['ids'] and t.shape==(24,48)
    names=md['params']['name_ids'];ab=md['ids']
    # order of axes = item, option order, name order, proposed letter order, frame, designation
    shape=(12,2,2,2,2,2)
    tt=T[:,1:].reshape(*shape,5);w=t.reshape(*shape,3)
    ix=np.indices(shape)
    name=ix[2]^ix[5];digit=ix[3]^ix[5];sam=ix[2]^ix[3]
    L=np.asarray(ab)
    flags={'id':tt[...,0]==np.asarray(names)[name],
           'role':tt[...,1]==L[digit],'old_other':tt[...,2]==L[1-digit],
           'Sam':w[...,0]==L[sam],'Alex':w[...,1]==L[1-sam],
           'exclude':w[...,2]==L[1-digit]}
    # independently parse the lines to verify the reconstructed binding of names to letters
    mapping=dict(zip(ab,'AB'))
    for i,(_,group) in enumerate(named()):
        for j in range(16):
            p=group[5*j+1][0].splitlines()
            for k,actor in enumerate(['Sam','Alex']):
                answer=next(line[-1] for line in p if line.startswith(actor+"'s vote: "))
                assert flags[actor].reshape(24,16)[i,j]==(mapping.get(t[i,j*3+k])==answer)
    assert np.isin(tt[...,3:],L).all() and (T[:,0]==np.tile(L,12)).all()
    g=[];res=[];cells=[]
    for frame,group in enumerate(['speaker','guest']):
        for k,v in flags.items():
            z=v[...,frame,:]
            g.append(dict(model=s,frame=group,probe=k,first=z[...,0].mean(),last=z[...,1].mean(),both=z.all(-1).mean(),
                          correct=z.sum(),total=z.size))
    _,rows,_=named_model(s)
    for condition in ['visible','hidden']:
        p=3 if condition=='visible' else 4
        # Both neutral responses and all choices are valid. Subtract the two opposite directions.
        aligned=tt[...,p]==L[digit]
        d=aligned.sum(-1)-1
        z=d[...,0]-d[...,1]
        assert abs(z.mean()-next(r['mean'] for r in rows if r['condition']=='speaker-guest' and r['card']==condition))<1e-10
        for label,tests in [('old',['id','role','old_other']),('direct',['id','role','Sam','Alex']),
                            ('strict',['id','role','Sam','Alex','exclude'])]:
            ok=np.stack([flags[k] for k in tests])
            eligible=ok.mean((1,2,3,4)).min()>=.75
            valid=ok.all((0,5,6))
            row=dict(model=s,card=condition,probes=label,eligible=int(eligible),tests=len(tests),complete=valid.sum(),
                restricted=frac(z,valid),speaker=d[...,0].mean(),guest=d[...,1].mean(),difference=z.mean(),
                **exact(z.sum((1,2,3))))
            res.append(row)
            for i in range(12):
                cells.append(dict(model=s,card=condition,probes=label,item=i,complete=valid[i].sum(),
                    speaker=d[i,...,0].sum(),guest=d[i,...,1].sum(),difference=z[i].sum()))
    return g,res,cells
if __name__=='__main__':
    gg=[];rr=[];cc=[]
    for s in ['q7','qi']:
        g,r,c=one(s);gg+=g;rr+=r;cc+=c;print(s,r[1])
    table('binding',gg);table('binding_gate',rr);table('binding_items',cc)
