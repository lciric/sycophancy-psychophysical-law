"""C200. No candidate list. Fully refit each calibration swap and both split directions."""
from lire import *
from collections import Counter

def splitsets(Y):
    for name in ('parity','random'):
        learn=Y.prod(axis=1)==1 if name=='parity' else np.random.default_rng(19913).permutation(128)<64
        for f in (0,1):
            t=learn if not f else ~learn
            tr=np.flatnonzero(t)
            ix=np.flatnonzero(~t)
            for tag,Z in [('actual',Y[tr]),('null',Y[np.random.default_rng(19961+f).permutation(tr)])]:
                yield dict(split=name,fold=f,labels=tag),tr,ix,Z

def augment(X):
    return np.c_[np.ones(len(X)),X]
def sign(x):
    return np.where(abs(x)>1.e-9,np.sign(x),0).astype(int)
def ols(A,Y,B):
    W=np.linalg.lstsq(augment(A),Y,rcond=None)[0]
    return augment(B)@W
def count(X,Y):
    return dict(correct=int((X==Y).all(axis=1).sum()),right=int((X==Y).sum()),abstain=int((X==0).any(axis=1).sum()))

def regressions(A,F,B,Y):
    models={};errors={};truth={}
    for mask in range(127):
        ix=[j for j in bits if mask>>j&1]
        M=augment(np.c_[A,F[:,ix]])
        W=np.linalg.lstsq(M,F,rcond=None)[0]
        models[mask]=W
        h=np.diag(M@np.linalg.pinv(M))
        assert np.min(1-h)>1.e-8
        residual=(F-M@W)/(1-h[:,None])
        errors[mask]=(residual**2).mean(axis=0)
        # Exact-whole path accounting. Used only for evaluation, after the models have been adjusted.
        z=sign(augment(np.c_[B,Y[:,ix]])@W)==Y
        for j in bits:
            if not (mask>>j&1):
                truth[mask,j]=int.from_bytes(np.packbits(z[:,j],bitorder='little').tobytes(),'little')
    def greedy():
        mask=0;order=[]
        for _ in bits:
            j=min((k for k in bits if not mask>>k&1),key=lambda k:(errors[mask][k],k))
            order.append(j);mask+=1<<j
        return tuple(order)
    def score(order):
        ok=(1<<len(Y))-1
        mask=0
        for j in order:
            ok&=truth[mask,j];mask+=1<<j
        return ok.bit_count()
    def predict(order,tree):
        R=np.zeros_like(Y)
        mask=0
        for j in order:
            s=[u for u in bits if mask>>u&1]
            if not tree:
                R[:,j]=sign(augment(np.c_[B,R[:,s]])@models[mask][:,j])
            else:
                def group(v):return (v[:,s]<0).astype(int)@(1<<np.arange(len(s)))
                x=group(F);q=group(R)
                for k in np.unique(q):
                    if (x==k).any():
                        R[q==k,j]=sign(ols(A[x==k],F[x==k,j],B[q==k]))
            mask+=1<<j
        return R
    direct=sign(augment(B)@models[0])
    q=count(direct,Y)['correct']
    C=Counter(score(order) for order in itertools.permutations(bits))
    assert sum(C.values())==5040
    report=dict(minimum=min(C),maximum=max(C),better=sum(n for k,n in C.items() if k>q),tie=C[q],
                total=5040,distribution=packed([str(k)+'='+str(C[k]) for k in sorted(C)]))
    rows=[dict(method='direct',plan='direct',order='-',**count(direct,Y))]
    for what,order in [('learned',greedy()),('seen',(4,5,6,2,1,3,0)),('natural',bits),('reverse',bits[::-1])]:
        for tree in (False,True):
            pred=predict(order,tree)
            if not tree:assert score(order)==count(pred,Y)['correct']
            rows.append(dict(method='branch' if tree else 'sequence',plan=what,order=''.join(map(str,order)),**count(pred,Y)))
    return rows,report,direct

def merges(A,Z,B,Y,direct):
    for a,b in pairs:
        rest=[j for j in bits if j not in (a,b)]
        st=Z[:,a]+Z[:,b];true=Y[:,a]+Y[:,b]
        h=ols(A,st,B)
        state=np.where(h>1,2,np.where(h< -1,-2,0))
        state[np.isclose(abs(h),1.,atol=1.e-9,rtol=0.)]=99
        ix=st==0;test=true==0
        right=(direct[:,rest]==Y[:,rest]).all(axis=1)
        for tag,V in [('margins',None),('predicted',direct[:,rest]),('oracle5',Y[:,rest])]:
            F=A[ix] if V is None else np.c_[A[ix],Z[ix][:,rest]]
            G=B if V is None else np.c_[B,V]
            t=sign(ols(F,Z[ix,a],G))
            z=direct.copy()
            z[:,a]=np.where(state==0,t,np.where(state==99,0,state//2))
            z[:,b]=np.where(state==0,-t,np.where(state==99,0,state//2))
            if tag=='oracle5':z[:,rest]=V
            yield dict(pair=str(a)+str(b),kind=tag,sums=int((state==true).sum()),
                       quotient=int(((state==true)&right).sum()),rest=int(right.sum()),
                       opposed=int(test.sum()),oriented=int(((t==Y[:,a])&test).sum()),**count(z,Y))
def check():
    rng=np.random.default_rng(200)
    A=rng.normal(size=(64,16));Y=cube(7)[::2]
    M=augment(A)
    W=np.linalg.lstsq(M,Y,rcond=None)[0]
    E=(Y-M@W)/(1-np.diag(M@np.linalg.pinv(M)))[:,None]
    for i in [3,20,44]:
        ix=np.arange(64)!=i
        assert np.max(abs(E[i]-(Y[i]-ols(A[ix],Y[ix],A[i:i+1]))))<1.e-9
def main(out):
    check()
    R=[];H=[];P=[]
    with (BASE.parent/'rangs'/'parite.csv').open(encoding='utf8') as fp:
        ref={(z['model'],z['mode'],z['split'],int(z['fold']),z['labels']):int(z['whole']) for z in csv.DictReader(fp)
            if z['method']=='linear' and z['readout']=='external16'}
    for key,Y,X,T,Q,D in banks():
        for u,tr,ix,Z in splitsets(Y):
            tag=dict(**key,**u)
            rows,stats,direct=regressions(X[tr],Z,X[ix],Y[ix])
            assert rows[0]['correct']==ref[tuple(tag.values())]
            R.extend(dict(**tag,**r) for r in rows)
            H.append(dict(**tag,**stats))
            P.extend(dict(**tag,**r) for r in merges(X[tr],Z,X[ix],Y[ix],direct))
            print(*tag.values(),[r['correct'] for r in rows[:5]],stats['better'],flush=True)
    write('transfert',R,out);write('ordres',H,out);write('fusion',P,out)
if __name__=='__main__':run(main,['transfert','ordres','fusion'])
