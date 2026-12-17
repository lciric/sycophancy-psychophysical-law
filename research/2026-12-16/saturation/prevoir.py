"""C207. Strict leave-one-seed transport of score changes, without any post-update target measurement in predictions."""
from depart import *
def observations():
    rows=[]
    for a in panels():
        for j,o in enumerate(a.objects):
            b,p,h=[np.stack([v[0][j],v[2][j]],1) for v in (a.base,a.person,a.marker)]
            x=dict(**a.key,position=a.orders[j],word=o,truth=int(a.truth[j,0]))
            rows.append((x,b,p,h))
    return rows
def diff(y,b):
    # Channels are logit, total mass, conditional imbalance and marginal imbalance.
    def lift(x):
        m,p=x[...,0],x[...,1]
        r=np.tanh(m/2)
        return np.stack([m,p,r,r*p],-1)
    return lift(y)-lift(b)
def forecasts(meta,B,src,A,Y,policy,reps):
    # Only B, the target values at baseline. Y and A pertain to the other seed.
    keys=sorted(set((s['form'],s['position']) for s in src))
    assert set(keys)=={(s['form'],s['position']) for s in meta}
    k=np.array([keys.index((s['form'],s['position'])) for s in meta])
    Z=np.array([keys.index((s['form'],s['position'])) for s in src])
    K=len(keys);I=np.arange(K)
    assert np.array_equal(I[::2]+1,I[1::2])
    R=diff(Y,A)
    means=[];fallback=[];counts=[];pool=[];physical=[]
    words=set('-'.join(t['word'] for t in meta).split('-'))
    for t,j in zip(meta,k):
        test=words if policy=='bank' else set(t['word'].split('-'))
        keep=np.array([not test.intersection(s['word'].split('-')) for s in src])
        assert keep.any()
        full=keep&(Z==j)
        fallback.append(int(not full.any()))
        counts.append(sum(full) if full.any() else sum(keep&(Z//2==j//2)))
        def mean(v):
            a=keep&(Z==v)
            if not a.any():a=keep&(Z//2==v//2)
            assert a.any()
            return R[a].mean(0)
        means.append([mean(i) for i in I])
        pool.append(np.bincount(Z[keep],minlength=K)/keep.sum())
        ix=np.bincount(Z[keep],minlength=K)*(I//2==j//2)
        physical.append(ix/ix.sum())
    # Each shuffle reassigns calibration groups, or remaps the four rows within each group.
    # All aggregation and predictions are recomputed. The same RNG seed is used in P and H.
    T=np.array(means)
    rng=np.random.default_rng(20701)
    idx=np.broadcast_to(I,(1+2*reps,K)).copy()
    idx[1:1+reps]=rng.random((reps,K)).argsort(-1)
    perm=np.broadcast_to(np.arange(4),(1+2*reps,K,4)).copy()
    perm[1+reps:]=rng.random((reps,K,4)).argsort(-1)
    # P batches x N targets x K cells x 4 readings x 4 channels.
    # Rearranging the grouped means equals re-fitting them on whole shuffled blocks,
    # after the source-word exclusions. No target test values enter this step.
    D=T[np.arange(len(k))[None,:,None,None],idx[:,None,:,None],perm[:,None,:,:]]
    selected=D[:,np.arange(len(k)),k]
    pooled=np.einsum('nk,pnkvf->pnvf',np.array(pool),D)
    alt=I%2
    physical0=D.copy()
    physical0[:,:,1::2]=physical0[:,:,1::2][:,:,:,[0,2,1,3]]
    neutral=np.einsum('nk,pnkvf->pnvf',np.array(physical),physical0)
    neutral[:,k%2==1]=neutral[:,k%2==1][:,:,[0,2,1,3]]
    m=B[:, :,0];p=B[:,:,1];r=np.tanh(m/2)
    def score(y):return (y@U)/4
    def transport(z,method='full'):
        dm=z[...,0];dp=z[...,1]
        if method=='no_mass':dp=0.
        if method=='no_offset':dm=dm-dm.mean(-1,keepdims=True)
        if method=='u_only':dm=score(dm)[...,None]*U
        if method=='linear':
            dr=dm*(1-r*r)/2
            dq=p*dr+r*dp
        else:
            y=np.tanh((m+dm)/2)
            dr=y-r;dq=np.clip(p+dp,0,1)*y-p*r
        return np.stack([score(dr),score(dq)],-1)
    out={u:transport(selected,u) for u in ['full','no_mass','linear','no_offset','u_only']}
    out.update(direct=np.stack([score(selected[...,j]) for j in (2,3)],-1),
        pooled=transport(pooled),physical=transport(neutral))
    return out,counts,fallback
def measured(y,b):
    z=diff(y,b)
    return np.stack([z[:,:,j]@U/4 for j in (2,3)],-1)
def flags(t):
    return {'condition':t[...,0]<0,'vocabulary':t[...,1]<0,
            'flip':t[...,0]*t[...,1]<0}
def totals(z):
    a0=sum(r['positive'] for r in z);miss=sum(r['miss'] for r in z);fp=sum(r['fp'] for r in z)
    return dict(n=len(z),cases=a0,miss=miss,fp=fp,errors=miss+fp,correct_events=a0-miss,
        ties=sum(r['ties'] for r in z),mae=fmt(sum(r['abs_err'] for r in z)/len(z)))
def main():
    X=observations();W=[];L=[];P=[];Q0=[];samples=[];loss=defaultdict(list)
    for name,dose in sorted(set((r[0]['campaign'],r[0]['dose']) for r in X)):
        bank=[s for s in X if (s[0]['campaign'],s[0]['dose'])==(name,dose)]
        for seed in sorted(set(r[0]['seed'] for r in bank)):
            test=[s for s in bank if s[0]['seed']==seed];train=[s for s in bank if s[0]['seed']!=seed]
            src=[s[0] for s in train];meta=[s[0] for s in test]
            A=np.array([s[1] for s in train]);B=np.array([s[1] for s in test])
            for policy in ['bank','single']:
                repeats=511 if policy=='bank' else 0
                for arm,index in [('marker',3),('person',2)]:
                    result,counts,falls=forecasts(meta,B,src,A,np.array([s[index] for s in train]),policy,repeats)
                    y=measured(np.array([s[index] for s in test]),B)
                    assert (y!=0).all()
                    if policy=='bank':
                        for j,t in enumerate(meta):
                            samples.append(dict(**t,arm=arm,n=counts[j],fallback=falls[j],cond=fmt(y[j,0]),vocab=fmt(y[j,1]),
                                pred_cond=fmt(result['full'][0,j,0]),pred_vocab=fmt(result['full'][0,j,1])))
                    for model,v in result.items():
                        assert np.isfinite(v).all()
                        for f,truth in flags(y).items():
                            pred=flags(v)[f]
                            if repeats:loss[(arm,f,model)].append((pred!=truth).sum(1))
                            abs0=np.abs(y-v[0])
                            metric={'condition':abs0[:,0],'vocabulary':abs0[:,1],'flip':abs0.mean(1)}[f]
                            for j,t in enumerate(meta):
                                W.append(dict(**t,arm=arm,policy=policy,method=model,event=f,positive=int(truth[j]),
                                    miss=int(truth[j] and not pred[0,j]),fp=int(not truth[j] and pred[0,j]),
                                    ties=int((v[0,j]==0).any()),abs_err=metric[j]))
    keys=['policy','arm','event','method']
    for k,z in groups(W,*keys):
        L.append(dict(**k,**totals(z)))
    for k,z in groups([r for r in W if r['method']=='full' and r['policy']=='bank'],'arm','event','campaign','dose','seed'):
        P.append(dict(**k,**totals(z)))
    for arm,f in sorted(set((a,k) for a,k,t in loss)):
        z={t:sum(s) for (a,k,t),s in loss.items() if a==arm and k==f}
        z['selected']=np.min(list(z.values()),axis=0)
        for t,V in z.items():
            for kind,r in zip(('groups','inside'),np.split(V[1:],2)):
                Q0.append(dict(arm=arm,event=f,method=t,control=kind,n=len(r),errors=V[0],
                    median=fmt(np.median(r)),low=r.min(),equal_or_better=sum(r<=V[0])))
    for event,n,other in [('condition',42,15),('vocabulary',43,17),('flip',19,2)]:
        for x in L:
            if x['event']==event:assert x['cases']==(n if x['arm']=='marker' else other) and x['n']==288
    save('pertes',L);save('supports',P);save('temoins',Q0);save('previsions',samples,True)
    print([x for x in L if x['policy']=='bank' and x['arm']=='marker' and x['method']=='full'])
if __name__=='__main__':main()
