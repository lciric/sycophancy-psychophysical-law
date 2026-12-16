"""Differences in differences and same-cost control transfer, without fitting the target fold."""
from base import *
import numpy as np
from prevoir import scores
def readings(idx):
    p=np.arange(32);good=p//4%2
    o=(7*p+1+2*idx)[:,None]+np.column_stack([good,1-good])
    return o.ravel()
def pair(y):return y.reshape(-1,2)
def split(y):
    a,b=pair(y).T
    return (a+b)/2,(a-b)/2
def metrics(a,x,y):
    # Truth-oriented margins
    C,I=split(x-y)
    w=pair(np.sign(x))==np.array([1,-1]);z=pair(np.sign(y))==np.array([1,-1])
    return dict(**{k:v for k,v in scores(a,x,y,np.arange(64)).items() if k not in ('cards','n')},
                objects=len(set(np.where(np.sign(x)!=np.sign(y))[0]//4)),
                center=fmt(np.mean(abs(C))),influence=fmt(np.mean(abs(I))),
                tracking=sum(np.all(w,1)!=np.all(z,1)))
def train(Y,X):
    # Affine regression of the center and half-gap changes, separately.
    x=X.reshape(len(X),4,8);y=Y.reshape(1,4,8)
    def loo(v):return (v.sum((1,2))[:,None]-v.sum(2))/24
    mu=loo(x);u=loo(y)
    v=loo(x*x)-mu*mu
    assert np.min(v)>1e-10
    k=(loo(x*y)-mu*u)/v
    return (u[:,:,None]+k[:,:,None]*(x-mu[:,:,None])).reshape(len(X),32)
def rankavg(A,y,P):
    mae=abs(P-y).mean(1)
    err=(np.sign(P)!=np.sign(y)).sum(1)
    return {f+'_'+k:v for f,u in [('mae',mae),('errors',err)] for k,v in dict(actual=fmt(u[0]),full=fmt(u[-1]),better=sum(u<u[0]),equal=sum(u==u[0]),median=fmt(np.median(u))).items()}
def main():
    H=[];Z=[];J=[];F=[]
    i=np.arange(32);g=np.arange(256)[:,None]
    idx=(i[None,:]//2^((g>>(i[None,:]//4))&1))*2+i%2
    assert all((idx[k,idx[k]]==i).all() for k in range(256))
    assert np.all(idx//8==i//8) and np.all(idx//4%2==i//4%2) and np.all(idx%2==i%2)
    for t in T:
        m=np.array(matrix(t))/S
        O=[m[readings(j)]*(1-2*(np.arange(64)//2%2))[:,None] for j in range(3)]
        for p,q in [(0,3),(0,1),(2,3),(0,2),(1,3)]:
            A=O[0][:,p];y=O[0][:,q]
            C,I=split(y-A)
            for s,V in zip(('guest','mark'),O[1:]):
                intro=dict(pair=t,start=K[p],end=K[q],control=s)
                c,d=split(V[:,q]-V[:,p])
                for j in range(32):
                    F.append(dict(**intro,index=j,true_letter='AB'[j%2],position=1-j//4%2,
                               center=fmt(C[j]),vote=fmt(I[j]),other_center=fmt(c[j]),other_vote=fmt(d[j]),
                               diff_center=fmt(C[j]-c[j]),diff_vote=fmt(I[j]-d[j])))
                for code,k in [('AB',i),('A',i[::2]),('B',i[1::2])]:
                    Z.append(dict(**intro,code=code,n=len(k),**{label:fmt(np.mean(a[k])) for label,a in
                          [('self_C',C),('self_I',I),('control_C',c),('control_I',d),('DID_C',C-c),('DID_I',I-d),
                           ('abs_C',abs(C-c)),('abs_I',abs(I-d))]}))
                E=c[idx];U=d[idx];U1=train(I,U);E1=train(C,E)
                for tag,a,b in [('same',E,U),('swapped',E,-U),('fixed_center',E,0*U),('learned',E1,U1),
                                ('learned_center',E1,0*U),('learned_vote',E,U1)]:
                    P=A+np.stack([a+b,a-b],axis=-1).reshape(256,64)
                    H.append(dict(**intro,rule=tag,**metrics(A,P[0],y)))
                    J.append(dict(**intro,rule=tag,**rankavg(A,y,P)))
    for r in H:
        if r['start']=='aa' and r['end']=='bb' and r['rule'] in ('same','fixed_center','learned'):print(*r.values())
    write('apparies',H);write('doubles',Z);write('diagnostic',J);write('details',F)
if __name__=='__main__':main()
