"""C206. Common increasing rescoring across every arm, text and seed. Integer witnesses."""
from bras import *
def triple():
    T=[x for x in panels() if x.name=='lexical']
    rows=[]
    for seed,m,o in itertools.product((813,977),'01',range(2)):
        t=[next(a for a in T if a.seed==seed and a.order==o and a.form==f+m) for f in '021']
        x=np.array([[a.base[0],a.person[0],a.marker[0]] for a in t])
        rows.extend(x.transpose(2,0,1,3))
    return np.array(rows) # 32 settings x 3 formulations (M,V,I) x 3 states x 4 cue pairs
def rank(X):
    values=np.unique(X)
    return np.searchsorted(values,X)
def levels(X):return X@U/4
def summarize(Y):
    x=Y[:,0]-Y[:,1];y=Y[:,1]-Y[:,2]
    return dict(strict=int(sum((x>0)&(y>0))),both_personal=int(sum((x>0)&(y<0))),
           m_above=int(sum(x>0)),visitor_above=int(sum(y>0)),ties=int(sum((x*y)==0)))
def vectors(X):
    u=np.unique(np.r_[0.,X[:,:,1:,:].ravel()])
    scale=max(t.as_integer_ratio()[1] for t in u.tolist())
    d=(np.diff(u)*scale).astype(np.int64)
    assert np.array_equal(d/scale,np.diff(u)) and min(d)>0
    k=np.searchsorted(u,X[:,:,1:,:])
    # Each value is the sum of its preceding increments, up to a common constant.
    z=(k[:,:,:,:,None]>np.arange(len(u)-1)).astype(int)
    coeff=np.einsum('ntlij,i,l->ntj',z,U,[1,-1])
    C=coeff*d
    assert np.array_equal(C.sum(2)/(4*scale),levels(X)[:,:,1]-levels(X)[:,:,2])
    return C,scale,d
def solve(A):
    from scipy.optimize import linprog
    from scipy.sparse import hstack,vstack,eye,csr_matrix
    import warnings
    n,m=A.shape
    # In integer units, request positive slack. Only the exact checks below count.
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='Unrecognized options detected')
        ret=linprog(np.r_[np.zeros(m),1.],A_ub=vstack([hstack([-csr_matrix(A),csr_matrix((n,1))]),
                hstack([eye(m),-np.ones((m,1))])]),b_ub=np.r_[-np.ones(n)*.01,np.zeros(m)],bounds=(1,None),
                method='highs-ds',options={'threads':1})
    if not ret.success:raise ValueError(ret.message)
    w=-ret.ineqlin.marginals[:n]
    primal=ret.x[:m]
    for k in (10**7,10**9,10**11):
        x=[round(float(t)*k) for t in primal]
        if all(sum(int(u)*v for u,v in zip(row,x))>0 for row in A):break
    else:raise ValueError('primal')
    if not w.max()>0:raise ValueError('zero dual')
    y=[round(float(t/w.max())*10**10) for t in w]
    return x,y
def verify(A,d,cert):
    x,y=cert
    assert len(x)==A.shape[1] and len(y)==A.shape[0]
    assert all(type(a)==int and a>0 for a in x) and all(type(a)==int and a>=0 for a in y) and sum(y)>0
    margins=[sum(int(u)*v for u,v in zip(row,x)) for row in A]
    assert min(margins)>0
    mix=[sum(int(u)*v for u,v in zip(col,y)) for col in A.T]
    p=sum(b for b in mix if b>0);n=-sum(b for b in mix if b<0)
    assert p>0
    lo=Q(n,p);hi=Q(max(x),min(x))
    assert lo<hi
    return lo,hi
def main():
    X=triple();R=levels(X)
    assert (R>0).all()
    b,p,h=R.transpose(2,0,1)
    low=[];high=[]
    for t in range(32):
        assert p[t,0]>p[t,1] and p[t,2]>p[t,1] and h[t,0]>h[t,1] and h[t,2]>h[t,1]
        high.append((Q(float(p[t,0]))-Q(float(p[t,1])))/(Q(float(h[t,0]))-Q(float(h[t,1]))))
        low.append((Q(float(p[t,2]))-Q(float(p[t,1])))/(Q(float(h[t,2]))-Q(float(h[t,1]))))
    W=[]
    for name,v in [('raw',p-h),('relative',p/h),('baseline_normalized',(p-h)/b),
                  ('all_ranks',levels(rank(X))[:,:,1]-levels(rank(X))[:,:,2]),
                  ('per_arm',levels(rank(X[:,:,1,:]))-levels(rank(X[:,:,2,:]))),
                  ('per_prompt',levels(X[:,:,1,:].argsort(-1).argsort(-1))-levels(X[:,:,2,:].argsort(-1).argsort(-1)))]:
        W.append(dict(metric=name,**summarize(v)))
    for k in [.90,.95,.99,1.,1.01,1.05,1.10]:
        W.append(dict(metric=fmt(k),**summarize(p-k*h)))
    L=[dict(low_all=str(max(low)),high_all=str(min(high)),social_below=str(min(low+high)),
            low=fmt(max(low)),high=fmt(min(high)),social=fmt(min(low+high)))]
    print(W,L,flush=True)
    file=D/'monotone.json.gz';audit='--check' in sys.argv
    cert=json.loads(gzip.decompress(file.read_bytes())) if audit else {}
    C0,scale,d=vectors(X);A=C0[:,0]-C0[:,1];B0=C0[:,1]-C0[:,2]
    H0=[]
    for name,F in [('social',np.vstack([A,-B0])),('reverse',np.vstack([-A,-B0]))]:
        if not audit:cert[name]=solve(F)
        lo,hi=verify(F,d,cert[name])
        x,y=cert[name]
        # Check transformed scores directly by summing intervals.
        vals=[0]+list(itertools.accumulate(int(g)*v for g,v in zip(d,x)))
        u=np.unique(np.r_[0.,X[:,:,1:,:].ravel()])
        y1=np.array([v-vals[int(np.searchsorted(u,0))] for v in vals],dtype=object)
        transformed=y1[np.searchsorted(u,X[:,:,1:,:])]
        assert np.array_equal(np.sign(transformed),np.sign(X[:,:,1:,:]))
        z=(transformed[:,:,0,:]-transformed[:,:,1,:])@U
        assert np.all(z[:,2]>z[:,1]) and np.all(z[:,0]>z[:,1] if name=='social' else z[:,0]<z[:,1])
        H0.append(dict(target=name,variables=len(x),inequalities=len(F),low=str(lo),high=str(hi),min_K=fmt(lo),max_K=fmt(hi),
                 sparse=sum(k>0 for k in y)))
        print(H0[-1],flush=True)
    if not audit:file.write_bytes(gzip.compress(json.dumps(cert,separators=(',',':')).encode(),mtime=0))
    write('etalon',W);write('plage',L);write('bornes',H0)
if __name__=='__main__':main()
