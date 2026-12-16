"""C176 & C178. Full-bank assignment, prediction, contamination. Input files are the remote measurements."""
from core import *
def factorial(n):return 1-2*((np.arange(2**n)[:,None]>>np.arange(n))&1)
def mask(y):return ((y<0).astype(int)@(1<<np.arange(y.shape[-1]))).astype(int)
def decode_bank(R,Y):
    # This function gets neither a pair of aligned matrices nor the candidate alternatives.
    return assign(-R@Y.T)
def shuffled(X,Y,rng):
    a=rng.permutation(len(X));b=rng.permutation(len(Y))
    sel=decode_bank(X[a],Y[b])
    return b[sel][np.argsort(a)]
def trial(X,Y,rng):
    m=len(X)
    sel=shuffled(X,Y,rng)
    rank=np.full_like(Y,-1)
    for k in range(Y.shape[1]):rank[np.argsort(-X[:,k],kind='stable')[:sum(Y[:,k]>0)],k]=1
    V=X@Y.T;C=np.diag(V)[:,None]-V;W=abs(Y[:,None]-Y[None]).sum(2)
    rad=radius(C,W)
    l,h,denom=verify(X,Y,rad)
    assert l==0 or np.array_equal(sel,np.arange(m))
    ctrl=np.column_stack([rng.permutation(x) for x in X.T])
    acc=lambda p:int(sum(p==np.arange(m)))
    return dict(n=m,correct=acc(sel),bits=(Y[sel]==Y).mean(),rank=sum((rank==Y).all(1)),
        shuffle=acc(shuffled(ctrl,Y,rng)),reverse=acc(shuffled(X[:,::-1],Y,rng)),
        radius_lower=l/denom,certified=int(l>0),upper=h/denom,distinct=len(np.unique(X,axis=0)),
        round3=acc(shuffled(X.round(3),Y,rng)),round4=acc(shuffled(X.round(4),Y,rng)))
def intrude(R,Y):
    # Only observations (randomly ordered), and the list of expected policies (separately shuffled).
    # All rows are sorted by ASSIGNED candidate. Convert the selected row to the supplied order at the end.
    n=len(Y);ix=np.argsort(decode_bank(R,Y))
    M=R[ix];V=M@Y.T
    gap=np.diag(V)[:,None]-V
    swap=gap+gap.T
    np.fill_diagonal(swap,np.inf)
    scale=np.linalg.norm(M-M.mean(0))
    D=np.c_[np.ones(n),Y];Q=np.eye(n)-D@np.linalg.pinv(D)
    F=Q@M
    col=np.linalg.norm(Q,axis=0)
    assert min(col)>1.e-7
    coef=Q/col
    cohere=np.linalg.norm(coef.T@F,axis=1)**2/max(np.linalg.norm(F)**2,1.e-30)
    raw=np.linalg.norm(F,axis=1)/max(1.e-15,scale)
    a=np.argmin(swap)//n
    pair=np.unravel_index(swap.argmin(),swap.shape)
    # Choose endpoint with less advantage over its partner, after centering margin columns.
    i,j=pair
    orient=(M[[i,j]]-M.mean(0))@(Y[i]-Y[j])
    a=i if orient[0]<=-orient[1] else j
    for label,b,u in [('swap',a,-swap.min()/max(1.e-15,scale)),('projection',int(cohere.argmax()),cohere.max()),
                        ('residual',int(raw.argmax()),raw.max())]:
        keep=np.arange(n)!=b
        par=np.linalg.lstsq(D[keep],M[keep],rcond=1.e-12)[0]
        allpol=factorial(9);unknown=allpol[~np.isin(mask(allpol),mask(Y))]
        assert len(unknown)==488
        alt=unknown[nearest(M[b:b+1],par[0]+unknown@par[1:])[0]]
        yield label,int(ix[b]),int(mask(Y[b])),int(mask(alt)),u
def contaminated(key,U,Y,rng):
    planned=Y[:24]
    for j in range(-1,12):
        R=U[:24].copy()
        if j>=0:R[j]=U[24+j]
        a=rng.permutation(24);b=rng.permutation(24)
        for label,idx,removed,alt,val in intrude(R[a],planned[b]):
            yield dict(**key,rule=label,sub=j,score=val,flagged=int(a[idx]),missing_hat=removed,intruder_hat=alt,
                missing=int(mask(Y[j])) if j>=0 else -1,actual=int(mask(Y[j+24])) if j>=0 else -1,
                localised=int(j>=0 and a[idx]==j),joint=int(j>=0 and a[idx]==j and alt==mask(Y[24+j])))
def summarize(rows):
    for k in sorted({(x['model'],x['mode'],x['seed'],x['rule']) for x in rows}):
        relevant=lambda x:(x['model'],x['mode'],x['seed'],x['rule'])==k
        sample=[x for x in rows if relevant(x)]
        a=[x for x in sample if x['sub']>=0]
        c=next(x['score'] for x in sample if x['sub']==-1)
        other=next(x['score'] for x in rows if x['model']==k[0] and x['mode']==k[1] and x['seed']!=k[2] and x['rule']==k[3] and x['sub']==-1)
        z=np.array([q['score'] for q in a])
        yield dict(model=k[0],mode=k[1],seed=k[2],rule=k[3],n=len(a),localized=sum(x['localised'] for x in a),joint=sum(x['joint'] for x in a),
                   missing=sum(x['missing']==x['missing_hat'] for x in a),auc=((z>c).mean()+.5*(z==c).mean()),false_alert=int(c>other),
                   alerts=(z>other).sum(),alert_joint=sum(x['score']>other and x['joint'] for x in a))
def parity(s,c,y):
    # All 128 labels remain eligible, even training labels.
    P=np.argsort(mask(y));assert np.array_equal(y[P],Z)
    v=np.array([p['test']['m'] for p in c['paths']])[P]-np.array(c['base']['m'])
    A=design(Z);deg=np.array([k.bit_count() for k in range(128)])
    pat=Z.prod(1)>0
    D=A[:,np.argsort(deg,kind='stable')];rng=np.random.default_rng(173)
    for d in [1,2,3,0]:
        plans=[pat] if d else [rng.permutation(pat) for j in range(50)]
        out=[]
        for f in plans:
            hits=bits=0;loss=[]
            for g in [f,~f]:
                if d:
                    a=A[:,deg<=d]
                    pred=a@(a[g].T@v[g]/64)
                else:_,pred,_=decode(D,g,v)
                guess=Z[nearest(v[~g],pred)]
                hits+=sum((guess==Z[~g]).all(1));bits+=(guess==Z[~g]).sum()
                loss.append(abs(v[~g]-pred[~g]).mean())
            out.append((hits,bits/896,np.mean(loss)))
        avg=np.mean(out,axis=0)
        yield dict(model=s,mode=c['mode'],degree=str(d) if d else 'random_ridge',exact=avg[0],bits=avg[1],mae=avg[2],
                    best=max(x[0] for x in out),trials=len(out),n=128)
def main(partial=False):
    a=[];b=[];cubes=[]
    for s in ['smol','pythia','third']:
        try:f=read('new-'+s)
        except FileNotFoundError:
            if partial:continue
            raise
        assert f['complete']
        for c in f['cases']:
            key=dict(model=s,mode=c['mode'],seed=c['seed'])
            rng=np.random.default_rng(176+c['seed'])
            Y=np.array([p['sign'] for p in c['paths']])
            X=np.array([p['train']['m'] for p in c['paths']])
            assert len(np.unique(Y,axis=0))==len(X)
            assert all(p['train']['t'] for p in c['paths'])
            if c['n']==7:
                cubes.extend(parity(s,c,Y));continue
            row=trial(X[:24],Y[:24],rng)
            t=np.array([p['train']['t'] for p in c['paths'][:24]])
            a.append(dict(**key,**row,free_ab=np.isin(t,f['ids']).mean(),twin_max=abs(X[0]-X[1]).max() if c['mode']=='twin' else None))
            if len(X)==36:b.extend(contaminated(key,X,Y,rng))
    d=list(summarize(b))
    for k,val in [('banques',a),('intrusions',b),('detection',d),('individuel',cubes)]:write(k,val)
    print([(r['model'],r['mode'],r['seed'],r['correct'],r['certified']) for r in a])
    print([(r['model'],r['mode'],r['degree'],r['exact']) for r in cubes])
if __name__=='__main__':main('--partial' in sys.argv)
