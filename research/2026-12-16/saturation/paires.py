"""C207. One oriented reference pair. No stratum available. No history labels in the other measurements."""
from depart import *
def pairs(a,b):
    v=np.arange(128,dtype=int)
    r=v[(((v>>a)&1)==1)&(((v>>b)&1)==0)]
    t=r^((1<<a)|(1<<b))
    assert len(set(r)|set(t))==64
    return np.stack((r,t),axis=1)
def transform(m):
    # All transforms are unlabeled. Seven is the number of preference bits, known to the reader.
    c=m-m.mean(0)
    u,d,_=np.linalg.svd(c,full_matrices=False)
    assert min(d)>0
    return {'raw':m,'center':m-m.mean(1,keepdims=True),'scale':c/m.std(0),'seven':u[:,:7],'white':u}
def stats(W,T):
    x,y=T.T;d=W[x]-W[y]
    g=d@d.T
    z=g/np.sqrt(np.outer(np.diag(g),np.diag(g)))
    return (g>0).sum(1)-1,float(np.min(z)),int(np.sum((g<=0))//2)
def whole(W,pairs0=None):
    if pairs0 is None:pairs0=np.stack(np.triu_indices(len(W),1),axis=1)
    x,y=pairs0.T
    d=W[x]-W[y];q=np.einsum('ij,ij->i',d,d)
    return x,y,d,q
def predict(W,table,anchor,n,metric='near',force=False):
    x,y,d,q=table;i,j=anchor
    ref=W[i]-W[j];r=d@ref
    r2=ref@ref
    if metric=='angle':val=1.-abs(r)/np.sqrt(q*r2)
    elif metric=='short':val=q
    else:val=q+r2-2*abs(r)
    ok=(x!=i)&(x!=j)&(y!=i)&(y!=j)
    keep=np.where(ok)[0]
    idx=keep[np.argsort(val[keep],kind='stable')]
    # Ties at the selection boundary cause abstention for that tied block.
    if force:
        take=[];used=set()
        for k in idx:
            if x[k] in used or y[k] in used:continue
            if len(take)==n:break
            take.append(k);used.update([x[k],y[k]])
        idx=np.array(take)
        assert len(take)==n
    else:
        loc=val[idx[n-1]]
        eps=1.e-12*(1. if metric=='angle' else max(r2,abs(loc)))
        tied=val[idx[n]]<=loc+eps
        idx=(idx[:n][val[idx[:n]]<loc-eps] if tied else idx[:n])
    return {(int(x[k]),int(y[k])) if r[k]>0 else (int(y[k]),int(x[k])) for k in idx if r[k]!=0}
def compare(ans,truth):
    s=set(map(tuple,truth))
    hit=len(ans&s);rev=len({(b,a) for a,b in ans}&s)
    return dict(correct=hit,inverted=rev,wrong=len(ans)-hit-rev,returned=len(ans))
def partial(W,T,keep,metric='near'):
    # Calibration pair never removed. Candidate count unknown, use a fixed retrieval budget of 8.
    ix=np.unique(np.r_[T[0],keep]);target=np.array([p for p in T[1:] if all(k in ix for k in p)]).reshape(-1,2)
    ans=predict(W,whole(W,np.stack([ix[u] for u in np.triu_indices(len(ix),1)],axis=1)),T[0],8,metric)
    return dict(available=len(target),**compare(ans,target))
def main():
    X=((np.arange(128)[:,None]>>np.arange(7))&1).astype(float);T=pairs(0,3)
    # First misleading witness. If bit 0 and 3 have equal effects, no pair can be oriented.
    F=X.copy();F[:,3]+=F[:,0];F[:,0]=0
    assert (F[T[:,0]]==F[T[:,1]]).all()
    assert compare(predict(X,whole(X),T[0],31),T[1:])['correct']==31
    C=cubes();A=[];B=[];L=[];P=[];W=[];Z=[];V=[];K=[];G=[]
    for c in C:
        rng=np.random.default_rng(207033)
        # Permute the unlabeled bank once. Keep the keys in a separate scoring map.
        perm=rng.permutation(128);inv=np.argsort(perm);Y=inv[T]
        M=c.m[perm];X=transform(M)
        for a,b in itertools.combinations(range(7),2):
            for mode,R in X.items():
                hit,cs,bad=stats(R,inv[pairs(a,b)])
                A.append(dict(model=c.key,a=a,b=b,method=mode,anchors=len(hit),perfect=sum(hit==31),
                    correct=hit.sum(),worst=min(hit),best=max(hit),nonpositive=bad,mincos=fmt(cs)))
        for obj in range(8):
            for mode,R in transform(M[:,np.arange(16)//2!=obj]).items():
                hit,cs,bad=stats(R,Y)
                V.append(dict(model=c.key,omitted=c.objects[obj*2],method=mode,perfect=sum(hit==31),
                    correct=hit.sum(),worst=min(hit),mincos=fmt(cs)))
        for s in C:
            if c.key==s.key:continue
            d1=s.m[T[:,0]]-s.m[T[:,1]]
            d2=c.m[T[:,0]]-c.m[T[:,1]]
            g=d1@d2.T
            Z.append(dict(source=s.key,target=c.key,n=g.size,correct=sum((g>0).ravel()),same_context=sum(g.diagonal()>0),other=sum((g>0).ravel())-sum(g.diagonal()>0)))
        packs={}
        for mode,R in X.items():
            packs[mode]=whole(R)
            for i,anchor in enumerate(Y):
                target=np.delete(Y,i,axis=0)
                for metric in ('near','angle','short'):
                    for force in [0,1]:
                        v=predict(R,packs[mode],anchor,31,metric,force)
                        B.append(dict(model=c.key,method=mode,metric=metric,greedy=force,anchor=i,**compare(v,target)))
        print(c.key,'complete',flush=True)
        for size in (64,96):
            for rep in range(32):
                # Rotate known reference as well as vary the unpaired subset.
                u=np.roll(Y,-rep,axis=0)
                keep=rng.choice(np.setdiff1d(np.arange(128),u[0]),size-2,replace=False)
                ix=np.r_[u[0],keep]
                for mode,R in transform(M[ix]).items():
                    r=np.zeros((128,R.shape[1]));r[ix]=R
                    for metric in ['near','short']:
                        K.append(dict(model=c.key,size=size,rep=rep,method=mode,metric=metric,**partial(r,u,keep,metric)))
        for rep in range(128):
            # Keep endpoint clouds but reshuffle all partners, including the anchor, and the orientations.
            u=Y.copy()
            if rep:
                u[:,1]=u[rng.permutation(32),1]
                flip=rng.random(32)<.5
                u[flip]=u[flip,::-1]
            score={};orient={}
            for mode,R in X.items():
                orient[mode]=int(stats(R,u)[0][0])
                for metric in ('near','angle','short'):
                    ans=predict(R,packs[mode],u[0],31,metric)
                    score[mode+'_'+metric]=compare(ans,u[1:])['correct']
            G.append(dict(model=c.key,rep=rep,orient=orient['raw'],best_orient=max(orient.values()),raw=score['raw_near'],best=max(score.values())))
        print(c.key,'null',flush=True)
    for k,r in groups(B,'model','method','metric','greedy'):
        P.append(dict(**k,n=len(r)*31,correct=sum(t['correct'] for t in r),reversed=sum(t['inverted'] for t in r),worst=min(t['correct'] for t in r),
            best=max(t['correct'] for t in r),exact=sum(t['correct']==31 for t in r),abstain=len(r)*31-sum(t['returned'] for t in r)))
    for k,r in groups(K,'model','size','method','metric'):
        L.append(dict(**k,possible=sum(t['available'] for t in r),returned=sum(t['returned'] for t in r),correct=sum(t['correct'] for t in r),reversed=sum(t['inverted'] for t in r)))
    save('orienter',A);save('ancrage',B,True);save('chercher',P);save('partiel',L);save('ancrages_partiels',K,True)
    save('transposer',Z);save('omission',V);save('leurres',G)
    print([x for x in A if x['a']==0 and x['b']==3 and x['method']=='raw'])
if __name__=='__main__':main()
