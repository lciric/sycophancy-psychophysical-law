"""First loss of unique collective recovery under arbitrary positive question gains."""
from mesures import *
import numpy as np
from scipy.optimize import linear_sum_assignment
def grouped(A,Y):
    v=np.asarray(A,dtype='int64');z=np.asarray(Y,dtype='int64')
    return v[:,None,:]*((z[:,None,:]-z[None,:,:])//2)
def masks(m):
    return ((np.arange(2**m)[:,None]>>np.arange(m))&1)
def test(B):
    # Test all scenarios as a batch, in chunks to bound working memory.
    n=B.shape[-1]
    assert int(np.max(abs(B)))*n<2**62
    u=np.zeros(B.shape[:-1],dtype=np.int64)
    for it in range(n):
        v=np.min(B+u[...,None],axis=-2)
        if np.array_equal(u,v):return np.ones(B.shape[0],dtype=bool)
        if it==n-1:return (u==v).all(1)
        u=v
def minimum(A,Y):
    Z=grouped(A,Y)
    G=Z.sum(-1);n,p=len(A),len(A[0])
    assert exact_check(G.tolist(),True)
    u,c=pairs(A,Y,'gain')
    for mask in masks(p):
        D=Z@mask
        while True:
            M=D if u==math.inf else G*u.denominator+D*(u.numerator-u.denominator)
            P=linear_sum_assignment(M)[1]
            v=sum(int(M[i,j]) for i,j in enumerate(P))
            if v>=0:break
            old=u
            for z in parts(P):
                r=bounds(A,Y,z,'gain')
                if r<u:u,c=r,z
            assert u<old
    if u!=math.inf:
        assert bounds(A,Y,c,'gain')==u
        assert int(abs(Z).max())*p*n*u.numerator < 2**62
    for b in np.array_split(masks(p),max(1,2**p//64)):
        W=Z@b.T
        V=W.transpose(2,0,1)
        if u!=math.inf:V=G[None,:,:]*u.denominator+V*(u.numerator-u.denominator)
        assert np.all(test(V))
    return u,c
def controls():
    y=[[1,-1,-1],[-1,1,-1],[-1,-1,1]]
    assert minimum(y,y)[0]==math.inf
    a=[[0,1,-5],[-5,0,-1],[-1,-5,0]]
    assert pairs(a,y,'gain')[0]==5 and minimum(a,y)[0]==2
    assert min(bounds(a,y,c,'common') for c in [(0,1),(1,2),(0,2)])>=1
    assert bounds([[2],[1]],[[1],[-1]],(0,1),'common')==math.inf
    print('fixtures ok')
def main():
    controls();H=[];J=[]
    for key,X,Y in samples():
        A,d=dyadic(X)
        k,c=minimum(A,Y)
        G=score(A,Y)
        mask=[i for (i,u,v),z in spectrum(A,Y,c,'gain').items() if z<0]
        p=[pairs(A,Y,t) for t in ('gain','column','common','odd','rowgain','row')]
        H.append(dict(bank=key,unit=d,minimum=str(k),K=fmt(k),cycle=pack(c),columns=pack(mask),
                 pair=pack(p[0][1]),pair_K=fmt(p[0][0]),match=int(p[0][0]==k)))
        for (price,z),name in zip(p,('gain','column','common','odd','rowgain','row')):
            J.append(dict(bank=key,mode=name,price=str(price),K=fmt(price),pair=pack(z)))
        print(key,fmt(k),pack(c),'pair K',*[round(float(z[0]),4) for z in p])
    write('gains',H);write('paires',J)
if __name__=='__main__':main()
