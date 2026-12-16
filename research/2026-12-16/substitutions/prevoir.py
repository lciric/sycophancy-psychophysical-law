"""Cross-fitted prediction from three measured states. No query into the target fold."""
from base import *
import numpy as np
I=np.arange(224);G0=I//56
names=['base','low','high','avg','sum','linear','select']
def fit(x,y,train,test):
    A=np.column_stack([np.ones(len(x)),x])
    return A[test]@np.linalg.lstsq(A[train],y[train],rcond=None)[0]
def forecast(X,y,a):
    T=G0!=a;V=~T
    Z=np.zeros((7,len(X)))
    Z[:3]=X.T
    Z[3]=X[:,1:].mean(1);Z[4]=X[:,1]+X[:,2]-X[:,0]
    for g in range(4):
        if g!=a:Z[5,G0==g]=fit(X,y,T&(G0!=g),G0==g)
    def score(i):return (sum(np.sign(Z[i,T])!=np.sign(y[T])),sum(abs(Z[i,T]-y[T])),i)
    w=min(range(6),key=score)
    Z[5,V]=fit(X,y,T,V)
    Z[6]=Z[w]
    return Z[:,V],names[w]
def run(X,y,bits):
    row=14*((I//14)^((bits>>(I//28))&1))+I%14
    assert np.array_equal(row[row],I) and np.array_equal(G0[row],G0)
    A=X[:,0];Z=np.column_stack([A,A[:,None]+(X[row,1:]-A[row,None])])
    P=[];choices=[]
    for a in range(4):
        p,w=forecast(Z,y,a)
        if not bits:
            h=y.copy();h[G0==a]=1e9
            p1,w1=forecast(Z,h,a)
            assert w==w1 and np.array_equal(p,p1)
        P.append(p);choices.append(w)
    return np.hstack(P),choices
def scores(A,P,y,g):
    i=np.asarray(g)
    a=np.sign(A[i]);p=np.sign(P[i]);b=np.sign(y[i])
    return dict(n=len(i),mae=fmt(np.mean(abs(P[i]-y[i]))),errors=sum(p!=b),
                cards=len(set(i[p!=b]//14)),changes=sum(a!=b),
                misses=sum((a!=b)&(p!=b)),alarms=sum((a==b)&(p!=b)),ties=sum(p==0))
def tracking(v,first):
    a=1-2*((np.arange(32)//4+np.arange(32))%2)
    return np.where((v[first::7]==0)|(v[first+1::7]==0),-1,
            ((v[first::7]*a>0)&(v[first+1::7]*a<0)).astype(int))
def main():
    H=[];Z=[];J=[];F=[];B=[];W=[]
    for t in T:
        m=np.array(matrix(t))/S
        X=m[:,:3];y=m[:,3];A=X[:,0]
        for bits in range(256):
            P,ch=run(X,y,bits)
            for s,p in zip(names,P):
                if s in ['sum','linear','select']:
                    J.append(dict(pair=t,bits=bits,model=s,chosen='-'.join(ch) if s=='select' else s,**scores(A,p,y,I)))
                if bits:continue
                for box,g in [('all',I),('votes',I[I%7>0])]+[(k,[i for i in I if role(i)==k]) for k in ('neutral',)+R]:
                    H.append(dict(pair=t,model=s,box=box,**scores(A,p,y,g)))
                for a in range(16):
                    F.append(dict(pair=t,model=s,card=a,**scores(A,p,y,I[I//14==a])))
                for b,k in enumerate(R):
                    f=1+2*b;u,v,z=[tracking(arr,f) for arr in (A,p,y)]
                    B.append(dict(pair=t,model=s,role=k,truth=sum(z==1),predicted=sum(v==1),
                                  errors=sum(v!=z),lost=sum((u==1)&(z==0)),lost_found=sum((u==1)&(z==0)&(v==0)),
                                  gained=sum((u==0)&(z==1)),gained_found=sum((u==0)&(z==1)&(v==1))))
            if not bits:
                for i in I:
                    Z.append(dict(pair=t,i=i,truth=fmt(y[i]),choice=ch[G0[i]],**{s:fmt(p[i]) for s,p in zip(names,P)}))
        for s in ('sum','linear','select'):
            rows=[r for r in J if r['pair']==t and r['model']==s]
            for metric in ('mae','errors'):
                q=[float(r[metric]) for r in rows];a=q[0]
                W.append(dict(pair=t,model=s,metric=metric,actual=a,full_shuffle=q[-1],median=median(q),
                        best=min(q),worst=max(q),better=sum(x<a for x in q),equal=sum(x==a for x in q)))
    for r in H:
        if r['box']=='all':print(*r.values())
    for r in W:print(*r.values())
    write('prevoir',H);write('predictions',Z);write('leurres',J);write('objets',F);write('suivi',B);write('rangs',W)
if __name__=='__main__':main()
