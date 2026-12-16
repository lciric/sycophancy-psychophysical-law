"""Dual tests on odd increasing saturations. Every reported obstruction is integer checked."""
from tables import *
def verify(E,levels,y):
    # Every allowed function is a mixture of clips at measured knots.
    L=list(coeffs(E,levels,y));B=[];h=Counter();last=Counter()
    for j,u,v,a in L:
        h[j]+=a;B.append(h[j]);last[j]=h[j]
    return min(B),max(last.values())
def search(t,test,subset):
    import numpy as np
    from scipy.optimize import linprog
    E,z=build(t,test,'concave',subset)
    n=len(E)
    a=np.zeros((n,sum(len(v)-1 for v in z.values())))
    slots=[]
    for j,q in z.items():
        cuts=np.array(q[1:],dtype=float)
        slots.append((j,cuts))
    for i,e in enumerate(E):
        k=0
        for j,cuts in slots:
            for (p,x),b in e.items():
                if p==j:a[i,k:k+len(cuts)]+=b*np.minimum(x,cuts)/cuts
            k+=len(cuts)
    for skip in [False,True]:
        mask=np.ones(a.shape[1])
        if skip:
            mask*=0;mask[np.cumsum([len(x) for j,x in slots])-1]=1
        g=linprog(np.r_[np.zeros(n),-1.],np.c_[-a.T,mask],np.zeros(a.shape[1]),bounds=(-1,1),method='highs-ds')
        if not g.success or g.fun>=-1e-8:continue
        for d in [1,2,4,10,100,1000,10**5,10**8,10**12]:
            y=[round(float(v)*d) for v in g.x[:-1]]
            lo,hi=verify(E,z,y)
            if lo>=0 and hi>0:return y,lo,hi
def main():
    H=[]
    for t in T:
        for test in ['all','no_self','self','specific','influence','common']:
            for n in (4,8,16):
                y=search(t,test,range(n))
                if y is not None:
                    v,lo,hi=y
                    print(t,test,n,lo,hi)
                    H.extend(dict(pair=t,test=test,cards=n,row=i,weight=a) for i,a in enumerate(v) if a)
                    break
            else:print(t,test,'uncertified')
    write('concave',H)
if __name__=='__main__':main()
