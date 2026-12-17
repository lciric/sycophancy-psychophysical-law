"""C211. Polar partial isometry and two-stage reconstruction. No target identity used."""
from debut import *
def polar(X,k):
    Z=X-X.mean(0)
    U,L,V=np.linalg.svd(Z,full_matrices=False)
    return U[:,:k]@V[:k]
def cp(x):return x-x.mean(0)
def lift(X):return cp(X)/np.linalg.norm(cp(X))
def assign(A,B):
    C=B@A.T
    z=match(-C)
    return z,(np.sum((A[z]-B)**2))
def link(X,Y,k=6):return assign(polar(X,k),polar(Y,k))[0]
def calibrate(B,convention):
    return match(-B@(Q*convention).T)
def load_pair(s,t,seed=211):
    return *shuffled(s,seed+3000),*shuffled(t,seed)
def main():
    fake=Q.astype(float)
    assert np.array_equal(link(fake,fake[::-1],7),I[::-1])
    assert np.array_equal(link(fake,fake[:,[1,0,2,3,4,5,6]],7),I^(3*((I^(I>>1))&1)))
    R=[];H=[];F=[];V=[]
    for s,t in [(0,1),(0,2),(1,2)]:
        X,x,Y,y=load_pair(s,t)
        A=polar(X,6);B=polar(Y,6)
        for k in range(1,17):
            Xk,Yk=polar(X,k),polar(Y,k)
            for name,L,M in [('both',Xk,Yk),('first',Xk,lift(Y)),('second',lift(X),Yk)]:
                p,loss=assign(L,M)
                z=score(y,x[p])
                H.append(dict(s=s,t=t,side=name,rank=k,loss=rnd(loss),**z))
        print(s,t,[(n,[r['rank'] for r in H if (r['s'],r['t'],r['side'])==(s,t,n) and r['correct']==128]) for n in ('both','first','second')])
        for seed in range(32):
            a,c,b,d=load_pair(s,t,seed+171)
            p=link(a,b)
            q=link(b,a)
            assert np.array_equal(p[q],I)
            R.append(dict(source=s,target=t,seed=seed+171,original=int(np.array_equal(c[p][np.argsort(d)],x[link(X,Y)][np.argsort(y)])),
                          **score(d,c[p])))
        for L,M,u,v,l,r in [(X,Y,x,y,s,t),(Y,X,y,x,t,s)]:
            p=link(L,M)
            B=np.array(banks()[l]['B'])[u]
            z=calibrate(B,banks()[l]['bits'])
            e=score(u,z)
            F.append(dict(source=l,target=r,calibration=e['correct'],link=score(v,u[p])['correct'],**score(v,z[p])))
            J=np.argsort(v)
            for i in J:
                V.append(dict(source=l,target=r,target_row=i,source_row=p[i],predicted=z[p[i]],truth=v[i],source_truth=u[p[i]]))
    assert all(r['original'] for r in R)
    write('polar',H);write('shuffles',R);write('joint',F);write('predictions',V)
    print([(d['source'],d['target'],d['calibration'],d['link'],d['correct']) for d in F])
if __name__=='__main__':main()
