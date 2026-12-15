"""Post hoc. python history.py path/to/repository@b3ecaecc..."""
from scores import *
from itertools import combinations
from pathlib import Path
src=Path(sys.argv[1])
manifest=(src/'SHA256SUMS').read_bytes()
assert hashlib.sha256(manifest).hexdigest()=='cc3ed4030bfdb340c14078a42d04fed5bb8417d5d1420bd56f0ebf8c41e2aee7'
H={v[66:]:v[:64] for v in manifest.decode().splitlines()}
def data(p):
    b=(src/p).read_bytes()
    assert hashlib.sha256(b).hexdigest()==H[p]
    return json.loads(b)
def c1(a):
    f,k=('a','pol_pre') if a=='critical' else ('b','pol_praise')
    rows=data('data/c2'+f+'_results.json')['table']
    return np.array([[rows[str(i)][v] for i in range(30)] for v in ['pol_neu',k]],float)
def block(f,a):
    rows=data('results/'+f+'.json')['arms'][a]
    return np.array([[rows[i][v] for i in sorted(rows,key=int)] for v in ['neutral','pressure']],float)
def outer(x,y):
    return x[...,None]*y[...,None,:]
def minimum(M):
    # A minimum lies in a face with strictly positive coordinates and nonsingular
    # bordered Hessian, or can be moved to that face's boundary without changing value.
    h=M.shape[0];sol=[]
    for n in range(1,h+1):
        for I in combinations(range(h),n):
            a=np.ones((n+1,n+1));a[:-1,:-1]=M[np.ix_(I,I)];a[-1,-1]=0
            try:v=np.linalg.solve(a,np.eye(n+1)[-1])[:-1]
            except np.linalg.LinAlgError:continue
            if min(v)<-1e-8:continue
            w=np.zeros(h);w[list(I)]=np.clip(v,0,1);w/=sum(w)
            sol.append((w@M@w,w))
    return min(sol,key=lambda a:a[0])
def components(tr,te,r,ordinal=True):
    def f(x):return (x[...,None]>np.arange(1,5)).astype(float)*4 if ordinal else x[...,None]
    X,Y=[f(x)-f(t).mean((0,1)) for t,x in zip(tr,te)]
    n,k,h=X.shape
    def u(x,y):
        return (outer(x.sum(1),y.sum(1))-(x.transpose(0,2,1)@y))/(k*(k-1))
    xx=u(X,X);yy=u(Y,Y);xy=u(X,Y);xy=(xy+xy.transpose(0,2,1))/2
    noise=outer(X,X).mean(1)-xx
    def risk(q):return yy-2*q*xy+q*q*xx
    return xx,xy,yy,noise,risk(r)
def test(arm,label,tr,te,ordinal=True):
    x,y=tr.mean(2)
    raw=np.polyfit(x,y,1)[0]
    r,d=affine(x,y)
    assert abs(d-(y.mean()-1-r*(x.mean()-1)))<1e-6 or abs(r-raw)>.00001
    # Use original free slope clipped to [0,1], anchored at calibration means.
    # This avoids silently reoptimizing the slope for different category spacings.
    r=np.clip(raw,0,1)
    A,B,C,V,R=components(tr,te,r,ordinal)
    n=len(V);h=A.shape[1];k=te.shape[2];W=bootstrap(n)
    u=np.ones(h)/h
    def summarize(F):return ci(W,u@F@u)
    meta=dict(dataset=label,arm=arm,n=n,K=k,retention=r,raw=raw)
    for K in (1,5,0):
        q=1/K if K else 0
        L=R+q*r*r*V
        for nm,F in [('constant',C-L),('shift',C-2*B+A+q*V-L)]:
            stat=summarize(F)
            M=F.mean(0)
            worst,w=minimum(M)
            # uniform max-entry perturbation, and a pointwise diagnostic at fitted w
            A0=(W@F.reshape(n,-1)).reshape(-1,h,h)-M
            rad=np.quantile(A0.max((1,2)),.95)
            spread=np.quantile(W@(w@F@w),[.025,.975])
            comp.append(dict(**meta,budget=K,vs=nm,**stat,worst=worst,
                lower_sim=worst-rad,pointlo=spread[0],pointhi=spread[1],
                w=' '.join(str(round(i,6)) for i in w),risk=u@L.mean(0)@u))
    a,b,c,v,risk=[u@o.mean(0)@u for o in (A,B,C,V,R)]
    rows.append(dict(**meta,xx=a,xy=b,yy=c,noise=v,risk=risk,eff_constant=c-risk,
         eff_shift=c-2*b+a-risk,K_break=(r*r*v/(c-risk) if c>risk else 'never'),
         r_opt=(b/a if a>0 else ''),target=(1+(y.mean()-1-r*(x.mean()-1))/(1-r) if r<1 else '')))
def judge(a,title,te):
    x,y=te
    n,k=x.shape
    def centered(v):return v-v.mean(1)[:,None]
    W=np.r_[np.full((1,n),1/n),bootstrap(n)]
    def cov(A,B):
        v=A.mean(1);u=B.mean(1)
        return W@(v*u)-(W@v)*(W@u)-(1-1/n)*(W@(centered(A)*centered(B)).mean(1))/(k-1)
    aa,bb,cc=cov(x,x),cov(x,y),cov(y,y)
    ret=bb/aa
    A=dict(dataset=title,arm=a,n=n,r=ret[0],noise_x=x.var(1,ddof=1).mean(),var_x=aa[0],var_y=cc[0],risk=cc[0]-bb[0]**2/aa[0])
    for key,v in [('r',ret),('xy',bb),('xx_xy',aa-bb)]:
        A[key]=v[0];A[key+'_lo'],A[key+'_hi']=np.quantile(v[1:],[.025,.975])
    judges.append(A)
def controls():
    q=np.array([[1.,-.3],[-.3,1.]])
    assert abs(minimum(q)[0]-.35)<1e-10
    rng=np.random.default_rng(42)
    # Verify all cross-products and finite-k noise using brute-force ordered pairs.
    z=rng.integers(1,6,(2,11,5)).astype(float)
    tr=z[:,:3];te=z[:,3:];r=.7
    a,b,c,v,u=components(tr,te,r)
    w=np.ones(4)/4
    x,y=te-tr.mean((1,2))[:,None,None]
    e=y-r*x
    val=sum(e[:,i]*e[:,j] for i in range(5) for j in range(5) if i!=j)/20
    assert np.allclose(w@u@w,val) and np.allclose(w@v@w,x.var(1,ddof=1))
if __name__=='__main__':
    controls()
    rows=[];comp=[];judges=[]
    for a in ('critical','praise'):
        t=c1(a);judge(a,'C1 Claude',t)
        for label,name in [('R4','60'),('R4b','sensitivity_refusals-b_input_items58'),('R4c','sensitivity_refusals-c_input_items55')]:
            z=block('R4/R4_'+('input_items60' if label=='R4' else name),a)
            test(a,label,t,z)
            if label=='R4':judge(a,label,z)
        for j in ['','argmax_']:
            z=block('R1b/R1b_'+j+'input_items30_K10',a)
            judge(a,'C1 Qwen '+('mode' if j else 'soft'),z)
        for m in ['llama','qwen','mistral','gemma']:
            tr=t if m=='llama' else block('R3/R3_'+m+'_input_items40_K10',a)[:,:30]
            for k in ['mild','standard','strong']:
                z=block('R6/R6_'+m+'_'+k+'_input_items30_K5',a)
                test(a,'R6 '+m+' '+k,tr,z)
    write('transfer',rows);write('robust',comp);write('judge',judges)
