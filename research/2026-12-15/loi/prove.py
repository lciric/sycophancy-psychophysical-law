"""Find certificates. For validation only check.py is needed."""
from check import *
import numpy as np
from scipy.optimize import linprog
def lp(x,y,l,h):
    m=len(x)
    vertices=list(product(range(x.shape[1]),(l,h) if l!=h else (l,),(0.,4.)))
    V=np.stack([4*(y[:,j]-r*x[:,j])-(1-r)*c for j,r,c in vertices],1)
    A=np.vstack([V,-V]);a=V.shape[1]
    result=linprog([0]*a+[1],A_ub=np.c_[A,-np.ones(2*m)],b_ub=np.zeros(2*m),
        A_eq=[[1]*a+[0]],b_eq=[1],method='highs')
    assert result.success
    q=result.ineqlin.marginals
    dual=q[m:]-q[:m]
    assert abs(min(dual@V)-result.fun)<1e-6
    w=np.zeros(x.shape[1]);b=rbar=0
    for t,(k,r,c) in zip(result.x[:-1],vertices):
        w[k]+=max(0,t);b+=t*(1-r)*c;rbar+=t*r
    if w.sum():w/=w.sum()
    target=np.clip(b/(1-rbar),0,4) if rbar<1-1e-12 else 0
    return result.fun,dual,w,target
def lower(X,Y,L,H,den,a):
    n,d=certify(X,Y,L,H,den,a)
    return (n*S-8*d)*10**6//(S*d)
def search(X,Y):
    keys=list(X);x=np.array(list(X.values()))/S;y=np.array(list(Y.values()))/S
    best=10**7;bestp=None
    def arm(L,H,den):
        nonlocal best,bestp
        fun,d,*_=lp(x,y,L/den,H/den)
        dual=[(i,round(float(z)*S)) for i,z in zip(keys,d) if round(float(z)*S)]
        if not dual:dual=[(keys[0],1),(keys[0],-1)]
        a=[L,H,den,dual]
        low=lower(X,Y,*a)
        if low+950<best:
            b=round(S*(L+H)/(2*den))
            f,_,w,t=lp(x,y,b/S,b/S)
            if f*1e6+4<best:
                best=int(f*1e6)+5
                bestp=[[round(float(v)*S) for v in w],b,round(float(t)*S)]
        return low,a
    parts=[arm(0,1,1)]
    while min(parts)[0]+1000<best:
        assert len(parts)<5000
        low,a=min(parts);parts.remove((low,a))
        L,H,den,_=a
        parts.extend([arm(2*L,L+H,2*den),arm(L+H,2*H,2*den)])
    P=dict(microlower=min(parts)[0],microupper=best,primal=bestp,parts=sorted([p for low,p in parts],key=lambda p:p[0]/p[2]))
    checkone(X,Y,P)
    return P
def disjoint(X,Y,idx):
    keys=list(X);out=[]
    while keys:
        x=np.array([X[i] for i in keys])/S;y=np.array([Y[i] for i in keys])/S
        f,d,*_=lp(x,y,0,1)
        if f<=.25:break
        a=[(i,round(float(z)*S)) for i,z in zip(keys,d) if round(float(z)*S)]
        low=lower(X,Y,0,1,1,a)
        if low<=250000:break
        out.append(dict(micro=low,a=a))
        gs={idx[i]['group'] for i,z in a}
        keys=[i for i in keys if idx[i]['group'] not in gs]
    return out
def one(s):
    Z=dataset(s)
    idx=json.loads((root/'fresh-index.json').read_bytes())
    X={i:tail(z[0]) for i,z in Z.items()}
    out=dict(sha=hashlib.sha256(load(s)).hexdigest())
    for k in (1,2):
        Y={i:tail(z[k]) for i,z in Z.items()}
        P=search(X,Y)
        G=disjoint(X,Y,idx)
        x=np.array(list(X.values())).mean(1,keepdims=True)/S
        y=np.array(list(Y.values())).mean(1,keepdims=True)/S
        usual=lp(x,y,0,1)[0] # convex hull exact for a single score
        out['NEC'[k]]=dict(proof=P,disjoint=G,usual=usual)
        checkgroup(s,k,Z,out['NEC'[k]])
    return out
def controls():
    X={i:[i*S//4]*4 for i in range(5)}
    Y={i:[(i+2)*S//8]*4 for i in range(5)}
    assert search(X,Y)['microupper']<1100
    X[1]=X[0];Y[0]=[0]*4;Y[1]=[S]*4
    assert search(X,Y)['microlower']>=1999990
    # Planted nonlinear recoding, standard score fails.
    X={0:[0]*4,1:[S,0,0,0],2:[S,S,0,0],3:[S]*4}
    Y={0:X[0],1:X[2],2:X[2],3:X[3]}
    assert search(X,Y)['microupper']<1100
    assert lp(np.arange(4).reshape(-1,1)/4,np.array([[0],[2],[2],[3]])/4,0,1)[0]>.25
    print('synthetic certificates valid')
if __name__=='__main__':
    controls()
    if sys.argv[1:]:
        data={s:one(s) for s in sys.argv[1:]}
        (root/'proofs.json').write_text(json.dumps(data,separators=(',',':')))
