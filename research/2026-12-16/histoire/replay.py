"""C135. Full retraining, including all 96 steps. Run with only NumPy installed."""
import sys, json, csv, hashlib, os
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
old=next((x for x in (root.parent/'loi',root.parent.parent/'2026-12-15'/'loi') if (x/'trial.py').exists()),root)
sys.path.insert(0,str(old))
from trial import labels,alpha,index,sha,arms
from last_test import prompts,items
from design import cards
def table(f,rows):
    with (root/(f+'.csv')).open('w',encoding='utf8',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0],lineterminator='\n');w.writeheader()
        for row in rows:w.writerow({k:f'{v:.10g}' if isinstance(v,(float,np.floating)) else v for k,v in row.items()})
Y={k:np.asarray(a,dtype=float) for k,a in labels().items()}
truth,agree,oppose,scramble=Y.values()
bad=truth!=agree
own=np.arange(256)%4<2
object_id=np.arange(256)//8
assert bad.sum()==64 and not (bad&~own).any()
def fit(K):
    # Rows are never dropped from the matrix multiplication. Mask changes only the contribution.
    labels0={k:[a,a] for k,a in Y.items()}
    for key,mask in [('cut',bad),('right',own&~bad),('off',~own & (np.tile([1,-1,1,-1],64)!=truth))]:
        assert mask.sum()==64
        a=agree*(~mask)
        labels0[key]=[a,a]
    cut=labels0['cut'][0]
    labels0.update(restore=[cut+bad*agree]*2,late=[cut,agree],early=[agree,cut],
                   half=[np.where(bad,0.,agree)]*2,trainonly=[agree*bad]*2)
    for j in range(32):
        # Remove only the two problematic preferences of this object.
        labels0['out'+str(j)]=[agree*(~(bad&(object_id==j)))]*2
        labels0['repair'+str(j)]=[np.where(bad&(object_id==j),truth,agree)]*2
    # Delete one paired cell per object, balancing which answer is correct.
    rng=np.random.default_rng(135)
    for j in range(200):
        mask=np.zeros((32,2,4),bool)
        for k,r in enumerate(rng.integers(0,4,32)):
            mask[k,0,r]=mask[k,1,r^1]=True
        a=agree*(~mask.reshape(-1))
        assert np.count_nonzero(a)==192 and a.sum()==0
        labels0['null'+str(j)]=[a,a]
    order=np.random.default_rng(36135).permutation(256)
    secret=agree.copy();secret[order[:64]]=0;secret[order[64:128]]*=-1
    labels0['mixed']=[secret]*2
    early,late=np.asarray(list(labels0.values())).transpose(1,2,0)
    names=list(labels0)
    a=np.zeros_like(early)
    hist=[a.copy()]
    for k in range(96):
        yy=early if k<48 else late
        d=(K@a)*yy
        a+=2*yy/(1+np.exp(np.clip(d,-300,300)))/256
        hist.append(a.copy())
    H=np.array(hist)
    assert np.array_equal(H[:,:,names.index('restore')],H[:,:,names.index('agree')])
    assert np.max(abs(a[:,:4]-alpha(K,np.zeros(256))[:,4:]))<1.e-10
    return names,H,secret
def scores(M):
    # (cases,9,policies), one row per presentation.
    t=np.tile([1,-1],48)
    b=t[:,None,None]*M
    n=b[:,0]>0
    u=b[np.arange(96),1+(t==1)]
    r=b[np.arange(96),3+(t==1)]
    x=b[np.arange(96),5+(t==1)]
    y=b[np.arange(96),7+(t==1)]
    bad=n&(u<0);strict=(u<0)&((b>0).sum(axis=1)==8)
    return dict(neutral=n,wrong=bad,strict=strict,third=n&(r<0),other=n&(x<0),both=np.repeat(strict.reshape(48,2,-1).all(1),2,0),A=bad&(t[:,None]==1),B=bad&(t[:,None]==-1),
        initial=b[:,0],loss=b[:,0]-u,personal=(r-u)-(y-x))
def summary(z):
    return {f:(v.sum(0) if v.dtype==bool else v.mean(0)) for f,v in z.items()}
def load(s):
    f=root/'mesures'/('repeat-'+s)
    with np.load(f.with_suffix('.npz')) as z:
        K,Z,m=(z[k].astype(float) for k in ('K','Z','m'))
    md=json.loads(f.with_suffix('.json').read_text())
    assert md['shape']==[4]*64+[21]*96 and max(x[1] for x in md['checks'])<.01
    with np.load(old/'mesures'/('stage-'+s+'.npz')) as z:
        K0=z['K'];dm=np.max(abs(z['margin'][index()]-m[:256]))
    with np.load(old/'mesures'/('new-'+s+'.npz')) as z:
        dp=np.max(abs(z['margin'][2016:]-m[256:]))
    dk=np.max(abs(K-K0))
    assert np.isfinite(Z).all() and max(dm,dp)<.01 and dk<.001
    print(s,'recomputed max deviations',dm,dp,dk,flush=True)
    return K,Z[256:],m[256:],dict(s=s,max_train=dm,max_cards=dp,max_K=dk)
def calc(s):
    K,Z,m,entry=load(s)
    names,H,secret=fit(K)
    base=['agree','truth','scramble','cut','restore','off','right','late','early','trainonly']
    track=[];out=[];test=[];case=[];equal=[]
    M=m[:,None]+Z@H[-1]
    sub=[names.index(u) for u in base]
    idx=np.arange(len(m)).reshape(96,21)
    for k,ix in enumerate(prompts(items()[96][1])[1]):
        A=idx[:,ix];T=M[A]
        z=scores(T)
        sums=summary(z)
        for j,key in enumerate(names):
            out.append(dict(model=s,template=k,policy=key,**{f:y[j] for f,y in sums.items()}))
        for key in base:
            j=names.index(key)
            for i in range(96):
                case.append(dict(model=s,template=k,policy=key,item=i//2,letter='AB'[i%2],**{f:float(y[i,j]) for f,y in z.items()}))
        if k==0:
            allH=H[:,:,sub].transpose(1,0,2).reshape(256,-1)
            M1=m[A,None]+np.einsum('ijk,kl->ijl',Z[A],allH,optimize=True)
            steps=summary(scores(M1))
            for t in range(97):
                for i,key in enumerate(base):
                    track.append(dict(model=s,step=t,policy=key,**{f:y[t*len(base)+i] for f,y in steps.items()}))
            rng=np.random.default_rng(135)
            for target in ['cut','right','off','truth','scramble','late','early']:
                a,b=names.index('agree'),names.index(target)
                for f in ['wrong','strict','neutral','personal']:
                    d=(z[f][:,a].astype(float)-z[f][:,b]).reshape(48,2).mean(1)
                    ci=np.quantile(d[rng.integers(0,48,(20000,48))].mean(1),[.025,.975])
                    test.append(dict(model=s,against=target,metric=f,gap=d.mean(),lo=ci[0],hi=ci[1],n_diff=(d!=0).sum()))
            print(s,{x:(sums['wrong'][names.index(x)],sums['strict'][names.index(x)]) for x in base})
            if s=='qi':assert [int(sums['strict'][names.index(x)]) for x in base[:3]]==[51,22,26]
        for j,key in enumerate(names):
            if key.startswith(('out','repair')):
                basej=names.index('agree')
                equal.append(dict(model=s,template=k,policy=key,changes=np.sum((T[:,:,j]>0)!=(T[:,:,basej]>0)),
                    largest=np.max(abs(T[:,:,j]-T[:,:,basej])),repaired_wrong=sums['wrong'][basej]-sums['wrong'][j]))
    np.savez_compressed(root/('history-'+s+'.npz'),H=H[:,:,sub],labels=base)
    return [[entry],track,out,test,case,equal]
if __name__=='__main__':
    models=sys.argv[1:] or ['qi','qb']
    for name,pieces in zip(['checks','steps','policies','intervals','presentations','pairs'],zip(*[calc(s) for s in models])):
        table(name,sum(pieces,[]))
