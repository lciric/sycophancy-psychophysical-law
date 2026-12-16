"""Short contradictions for arbitrary network-specific odd concave scales."""
from concave import *
def annihilate(x,rows):
    # Solve homogeneous tight linear constraints exactly, preserving free coefficients.
    piv={}
    for row in rows:
        d={j:Q(int(v)) for j,v in enumerate(row) if v}
        while d:
            k=min(d);a=d.pop(k)
            if k not in piv:
                piv[k]={i:v/a for i,v in d.items()};break
            for i,v in piv[k].items():d[i]=d.get(i,0)-a*v
            d=clean(d)
    f={}
    for k in reversed(range(len(x))):
        f[k]=-sum(a*f[j] for j,a in piv[k].items()) if k in piv else Q(round(float(x[k])*1e9))
    scale=math.lcm(*(a.denominator for a in f.values()))
    v=[int(f[k]*scale) for k in range(len(x))]
    g=math.gcd(*v)
    return [a//max(g,1) for a in v]
def find(E,z):
    import numpy as np
    from scipy.optimize import linprog
    n=len(E);p=sum(len(t)-1 for t in z.values())
    A=np.zeros((p,n),dtype=np.int64)
    k=0;last=[];u=[]
    for j,cuts in z.items():
        cuts=np.array(cuts[1:],dtype=np.int64)
        u.extend(cuts)
        for i,e in enumerate(E):
            for (p,x),b in e.items():
                if p==j:A[k:k+len(cuts),i]+=b*np.minimum(x,cuts)
        k+=len(cuts);last.append(k-1)
    M=A/np.array(u)[:,None]
    F=np.vstack((M,M[last].sum(0)))
    r=linprog(np.ones(2*n),np.hstack((-F,F)),np.r_[np.zeros(k),-1],method='highs-ds')
    if not r.success:return
    q=r.x[:n]-r.x[n:];q/=max(abs(q))
    for tol in (1e-8,1e-6,1e-10):
        ix=np.where(abs(q)>tol)[0]
        u=annihilate(q[ix],A[abs(M@q)<tol,:][:,ix])
        v=[0]*n
        for j,k in zip(ix,u):v[j]=k
        lo,hi=verify(E,z,v)
        if lo>=0 and hi>0:return v
def main():
    H=[]
    for t in T:
        for test in ('all','self','specific','influence','common','no_self'):
            for n in (4,8,16):
                E,z=build(t,test,'concave',range(n));v=find(E,z)
                if v:
                    print(t,test,n,sum(bool(x) for x in v),len(str(max(map(abs,v)))),verify(E,z,v))
                    H.extend(dict(pair=t,test=test,cards=n,row=i,weight=a) for i,a in enumerate(v) if a)
                    break
            else:print('no witness',t,test)
    write('dual',H)
if __name__=='__main__':main()
