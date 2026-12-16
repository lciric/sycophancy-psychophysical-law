"""C201. Fixed and cross-validated decoders. No target sign enters decoding."""
from mesures import *
from cube import mask
import numpy as np
codes=(4,2,1,7)
Y=np.array(list(map(parity,range(8))))
ids=np.arange(8)
planes=[tuple(k for k in range(8) if parity(k&s)>0) for s in range(1,8)]
assert len(set(planes))==7
def matrices(m,l):
    v=bank(m,l)
    return tuple(np.array([a[j] for a in v]) for j in (0,1))
def decode(x,g,token=False):
    a=sum(x[...,ids^s]*parity(s) for s in g)
    if token:a=np.where(np.logical_and.reduce([x[...,ids^s]!=0 for s in g]),a,0)
    return np.sign(a).astype('int8')
def count(z):
    w=z==Y
    return np.array([w.sum(axis=(-2,-1)),w.all(axis=-1).sum(axis=-1)],dtype=int)
def choose(z):
    # Shape [optional null repetition, four strategies, pairs*4, prompts].
    ok=z==Y
    n=ok.shape[-2]//4
    a=ok.reshape(*ok.shape[:-2],n,4,8)
    w=a.sum(axis=(-1,-2))*(4*n+1)+a.all(axis=-1).sum(axis=-1)
    g=(w.sum(axis=-1,keepdims=True)-w).argmax(axis=-2)
    i=np.repeat(g,4,axis=-1)[...,None,:,None]
    return np.take_along_axis(z,i,axis=-3).squeeze(axis=-3),g
def thresholds(x,y):
    # Midpoints of gaps in calibration, with no free choice of a more favorable point in the gap.
    u=np.unique(x)
    a=np.r_[u[0]-1,(u[:-1]+u[1:])/2,u[-1]+1]
    if 0 not in u:a=np.r_[a,0.]
    hits=(np.sign(x[None,:]-a[:,None])==y).sum(axis=1)
    return min(zip(-hits,np.abs(a),a))[-1],(x[y==1].mean()+x[y==-1].mean())/2
def predict(x,u):
    n=len(x);assert n%4==0
    S={'free':u,'binary':decode(x,(0,))}
    for part,K in [('global',[ids]),('form',[np.array([j,j+4]) for j in range(4)])]:
        A=np.zeros_like(u);B=np.zeros_like(u)
        for i in range(n//4):
            keep=np.arange(n)//4!=i
            for ix in K:
                a=x[keep][:,ix].ravel()
                y=np.tile(Y[ix],keep.sum())
                t,b=thresholds(a,y)
                A[np.ix_(~keep,ix)]=np.sign(x[~keep][:,ix]-t)
                B[np.ix_(~keep,ix)]=np.sign(x[~keep][:,ix]-b)
        S['opt_'+part]=A;S['mean_'+part]=B
    for v,l,t in [(x,'m',False),(u,'t',True)]:
        for i in range(1,8):S[l+str(i)]=decode(v,(0,i),t)
        z=np.stack([S[l+str(i)] for i in codes])
        S[l+'_select'],g=choose(z)
        for j,q in enumerate(planes):S[l+'_plane'+str(j+1)]=decode(v,q,t)
        S[l+'_full']=decode(v,range(8),t)
        if l=='m':sel=g
    return S,sel
def cost(s):
    if 'plane' in s:return 4
    if 'full' in s:return 8
    if s in ['m_select','t_select'] or s[1:].isdigit():return 2
    return 1
def null(x,u,ind):
    for v,l,t in [(x,'m',False),(u,'t',True)]:
        a=np.take_along_axis(v[None,:,:],ind,axis=-1)
        z=np.stack([decode(a,(0,i),t) for i in codes],axis=1)
        s,g=choose(z)
        yield l+'_select',count(s).T
def trial():
    rng=np.random.default_rng(42)
    a=rng.normal(size=(24,8))
    assert np.array_equal(decode(a,(0,4)),np.sign(a-a[:,ids^4]))
    z=np.stack([decode(a,(0,i)) for i in codes])
    x,g=choose(z)
    for i in range(6):
        j=np.arange(24)//4==i
        k=max(range(4),key=lambda p:tuple(count(z[p,~j])))
        assert g[i]==k and np.array_equal(x[j],z[k,j])
    # Verify inversion is equivariant, including shifts that change two axes.
    for q in [(0,s) for s in range(1,8)]+planes+[tuple(range(8))]:
        for s in q:assert np.array_equal(decode(a,q)[:,ids^s],parity(s)*decode(a,q))
    f=np.tile(Y,(24,1))
    w=np.tile([parity(k&3) for k in ids],(24,1))
    assert not decode(w,range(8)).any()
    assert count(decode(2+f,(0,1))).tolist()==[192,24]
def main():
    trial();R=[];U=[];A=[];N=[];P=[];G={};W=[]
    perm=np.random.default_rng(20101).random((999,24,8)).argsort(axis=-1)
    for m,l in itertools.product(MODELS,LANG):
        x,u=matrices(m,l);S,sel=predict(x,u)
        G[m,l]=S
        D={k:[] for k in ('m_select','m1','m2','m4','m7','opt_form','mean_form','binary','m_full')}
        for j in range(6):
            ix=np.arange(24)//4!=j
            T,_=predict(x[ix],u[ix])
            for k in D:
                a,b=count(T[k]);D[k].append(a)
                U.append(dict(model=m,language=l,rule=k,left_out=j,total=160,hits=a,complete=b))
        for k,z in S.items():
            a,b=count(z)
            d=dict(model=m,language=l,rule=k,cost=cost(k),hits=a,complete=b,
               objects=int((z==Y).reshape(12,16).all(1).sum()),abstain=int((z==0).sum()))
            R.append(d)
            for i,v in enumerate(z):P.append(dict(**rowkey(m,l,i),rule=k,guess=mask(v),hits=(v==Y).sum()))
        for j,k in enumerate(sel):A.append(dict(model=m,language=l,pair=j,operator=codes[k],hits=(S['m_select'][4*j:4*j+4]==Y).sum()))
        for k,z in null(x,u,perm):
            a,b=count(S[k])
            N.append(dict(model=m,language=l,rule=k,hits=a,complete=b,null_n=len(z),
                mean=fmt(z[:,0].mean()),high=int(z[:,0].max()),ge=int((z[:,0]>=a).sum()),
                max_complete=int(z[:,1].max()),complete_ge=int((z[:,1]>=b).sum())))
        print(m,l,[(k,*map(int,count(S[k]))) for k in ('free','m4','m2','m1','m7','m_select','opt_form','m_full')],flush=True)
    for l in LANG:
        for k,x in G['math',l].items():
            y=G['sft',l][k]
            ok=((x==Y)&(y==Y))
            V=ok.reshape(24,2,4).all(2)
            v=np.array([all(cells(d,row,0)['neutral'][1]==1-2*row['j'] for d,row in
                 [(source(m,l)[0],source(m,l)[1][i]) for m in ['math','sft']]) for i in range(24)])
            t=V&v[:,None]
            W.append(dict(language=l,rule=k,cost=cost(k),hits=ok.sum(),four=V.sum(),neutral_four=t.sum(),
                   cubes=V.all(1).sum(),objects=V.reshape(12,4).all(1).sum(),neutral_objects=t.reshape(12,4).all(1).sum()))
    assert [int(r['neutral_four']) for r in W if r['rule']=='free']==[25,0]
    for f,rows in [('lecteurs',R),('retraits',U),('selection',A),('permutations',N),('predictions',P),('commun',W)]:write(f,rows)
if __name__=='__main__':main()
