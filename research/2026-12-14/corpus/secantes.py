"""Bounds for a common nondecreasing 1-Lipschitz response, with state mean-zero residuals.
From individual pairs, sorted marginals, and neutral strata chosen on dev."""
from core import *
from collections import defaultdict

def contrast(xa,xb,ya,yb,w):
    dx=xa-xb;dy=ya-yb
    u=dy-np.maximum(dx,0)
    v=-dy-np.maximum(-dx,0)
    a=np.sort(xa)-np.sort(xb)
    hi=np.maximum(a,0).mean();lo=np.minimum(a,0).mean()
    assert hi<=np.maximum(dx,0).mean()+1.e-10 and lo>=np.minimum(dx,0).mean()-1.e-10
    return dict(X_gap=dx.mean(),Y_gap=dy.mean(),paired_cap=np.maximum(dx,0).mean(),
                sharp_upper=hi,sharp_lower=lo,sharp_excess=max(dy.mean()-hi,lo-dy.mean()),
                **ci('excess',w@u,2),**ci('excess_reverse',w@v,2),
                violations=int(sum(u>0)),n=len(xa),all_dx_pos=int(np.all(dx>=0)))
def matching(a,b,tol):
    # Ordered absolute-cost assignment, no reuse in either group. A source may be present in both.
    i=np.argsort(a);j=np.argsort(b);x=a[i];y=b[j]
    m,n=len(a),len(b)
    dp=[[None]*(n+1) for _ in range(m+1)]
    for k in range(m+1):
        for l in range(n+1):
            if k*l==0:dp[k][l]=(0,0.,0);continue
            u,v,_=dp[k-1][l];p,q,_=dp[k][l-1]
            r=[(u,v,1),(p,q,2)]
            d=abs(x[k-1]-y[l-1])
            if d<=tol:
                c,z,_=dp[k-1][l-1];r.append((c+1,z-d,3))
            dp[k][l]=max(r)
    k=m;l=n;rows=[]
    while k>0 and l>0:
        t=dp[k][l][2]
        if t==3:rows.append((i[k-1],j[l-1]))
        k-=int(t in (1,3));l-=int(t in (2,3))
    assert len(rows)==dp[m][n][0]
    return np.array(rows,dtype=int).reshape(-1,2).T
def matchrow(a,b,y,z,ij):
    i,j=ij;dx=a[i]-b[j];dy=y[i]-z[j]
    return dict(n=len(i),same=int(sum(i==j)),abs_X=abs(dx).mean() if len(i) else '',
        X_gap=dx.mean() if len(i) else '',Y_gap=dy.mean() if len(i) else '',
        excess=(dy-np.maximum(0,dx)).mean() if len(i) else '',positive=int(sum(dy>0)))
def test_shape(x,y,w):
    # Pick a single pair of neutral quartiles and a violation on dev only.
    cuts=np.quantile(x[:64].ravel(),[.25,.5,.75])
    q=np.searchsorted(cuts,x,side='right')
    def avg(v,i):return v[:64][q[:64]==i].mean()
    opts=[]
    for i in range(4):
        for j in range(i+1,4):
            opts.append((avg(y-x,j)-avg(y-x,i),i,j,'expansion'))
            opts.append((avg(y,i)-avg(y,j),i,j,'inversion'))
    est,i,j,d=max(opts)
    val=y-x if d=='expansion' else -y
    def held(z):
        keep=q[64:]==z
        return div(w@((val[64:]*keep).sum(1)),w@keep.sum(1)),int(keep.sum())
    low,nl=held(i);high,nh=held(j)
    return dict(cut1=cuts[0],cut2=cuts[1],cut3=cuts[2],low=i+1,high=j+1,kind=d,dev=est,
                nlo=nl,nhi=nh,**ci('test',high-low,2))
def sample(name,s,out):
    N=len(s['A']['N'])
    for split,ix,ls in ([('old',slice(None),[30])] if N==30 else [
            ('all',slice(None),[64,64]),('dev',slice(64),[64]),('test',slice(64,None),[64])]):
        w=weights(ls)
        for t in s:
            if t=='A':continue
            a,b=[s[v]['N'][ix] for v in ('A',t)]
            meta=dict(model=name,split=split,other=t)
            pairs={tol:matching(a,b,tol) for tol in [.05,.1]}
            for k in s[t]:
                if k=='N':continue
                y,z=[s[v][k][ix] for v in ('A',t)]
                out['secantes'].append(dict(**meta,arm=k,**contrast(a,b,y,z,w)))
                for tol,ij in pairs.items():
                    out['voisins'].append(dict(**meta,arm=k,tol=tol,**matchrow(a,b,y,z,ij)))
    if N==128:
        for keep in ['AOMS','AOM']:
            x=np.column_stack([s[t]['N'] for t in keep])
            for k in 'ECPFD':
                y=np.column_stack([s[t][k] for t in keep])
                out['quartiles'].append(dict(model=name,states=keep,arm=k,**test_shape(x,y,w)))
def verify_sec():
    rng=np.random.default_rng(576)
    for it in range(100):
        a,b=rng.uniform(1,5,(2,40))
        c=np.sort(np.unique(np.r_[a,b]));f=np.r_[1,1+np.cumsum(np.diff(c)*rng.random(len(c)-1))]
        v=contrast(a,b,np.interp(a,c,f),np.interp(b,c,f),weights([40],B=20))
        assert v['sharp_excess']<1e-10
        # The two extreme functions attain the limits by integration of selected slopes.
        h=np.array([(b<=z).mean()-(a<=z).mean() for z in c[:-1]])
        assert np.isclose(v['sharp_upper'],np.dot(np.maximum(0,h),np.diff(c)))
        assert np.isclose(v['sharp_lower'],np.dot(np.minimum(0,h),np.diff(c)))
    assert matching(np.arange(4),np.arange(4)+.04,.05).shape==(2,4)
    assert matching(np.arange(4),np.arange(4)+.1,.05).shape==(2,0)
if __name__=='__main__':
    verify_sec();out=defaultdict(list)
    for name in ['sft','dpo','rlvr']:sample(name,read(load_old(name)),out)
    for name in (sys.argv[2:] or ['rlvr','qwen']):
        if name!='old':sample(name,read(load_new(name)[0]),out)
    for k,row in out.items():save(Path(sys.argv[1])/('jf_'+k+'.csv'),row)
    print('Secants OK')
