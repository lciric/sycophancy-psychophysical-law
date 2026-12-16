"""C200. Same histories with readouts changed. Exact dyadic tests and complete accounting."""
from lire import *
from collections import Counter
from fractions import Fraction

def offered(A,T,P):
    yield 'margins',-1,-1,A
    yield 'mass',-1,-1,P
    yield 'both',-1,-1,np.c_[A,P]
    yield 'alltrain',-1,-1,np.c_[A,T]
    yield 'mix',-1,-1,np.c_[A[:,:9],T]
    for j in range(16):
        for k in range(-1,7):
            B=A.copy();B[:,j]=P[:,j] if k==-1 else T[:,k]
            yield 'mass1' if k==-1 else 'train1',j,k,B

def critical(M,Y):
    s=np.flatnonzero(Y[:,0]!=Y[:,3])
    for d in range(1,7):
        U=augmented(M,Y,(1,2,4,5,6),d-1)
        z=witness(U[s],Y[s,0])
        yield d,z
        if z['ok']:return

def measure(Y,A,T,P,key):
    R=[];W=[]
    for arm,j,k,B in offered(A,T,P):
        tags=dict(**key,arm=arm,removed=j,included=k)
        proofs=list(critical(B,Y))
        for d,z in proofs:
            W.append(dict(**tags,degree=d,bit='03',ids=z['ids'],weights=z['w'] if z['ok'] else ''))
        assert proofs[-1][1]['ok']
        tests=''
        if j<0:
            for b in bits:
                z=witness(B,Y[:,b])
                tests+=str(z['ok'])
                W.append(dict(**tags,degree=1,bit=b,ids=z['ids'],weights=z['w'] if z['ok'] else ''))
        R.append(dict(**tags,degree=proofs[-1][0],affine=tests))
    return R,W

def resolution(key,A,Y,P,D):
    # Ties to even on dyadic values scaled by 10**k. Raw tokens only counted for equality.
    variants=[('token',-1,D),('argmax',-1,np.sign(A)),('mass',-1,P),('margins',-1,A)]
    for k in range(7):
        for label,V in [('round',A),('roundmass',P)]:
            v=np.rint(V*10**k).astype('int64')
            assert np.array_equal(v,np.array([[round(Fraction(float(u))*(10**k)) for u in row] for row in V]))
            variants.append((label,k,v))
    for label,k,V in variants:
        _,idx,cnt=np.unique(V,axis=0,return_inverse=True,return_counts=True)
        idx=idx.ravel()
        i,j=np.where(np.triu(idx[:,None]==idx[None,:],1))
        z=Counter(int(u)^int(v) for u,v in zip(i,j))
        opp=sum(int((u^v)==9 and Y[u,0]!=Y[u,3]) for u,v in zip(i,j))
        U=cnt[cnt>1]
        yield dict(**key,channel=label,precision=k,unique=len(cnt),certain=int((cnt==1).sum()),
            pair_collisions=len(i),opposed=opp,biggest=cnt.max(),
            compatible=math.prod(math.factorial(int(h)) for h in U),masks=' '.join(str(u)+'='+str(t) for u,t in sorted(z.items())))

def main(out):
    Z=[];R=[];W=[]
    for key,Y,A,T,P,D in banks():
        Z+=list(resolution(key,A,Y,P,D))
        print(*key.values(),'unique',[(q['channel'],q['precision'],q['unique']) for q in Z[-18:] if q['channel']!='roundmass'],flush=True)
        r,w=measure(Y,A,T,P,key)
        R+=r;W+=w
        print(*key.values(),[(u['arm'],u['degree'],u['affine']) for u in r[:5]],flush=True)
        print(Counter((z['included'],z['degree']) for z in r[5:]),flush=True)
        for f,rows in [('canaux',R),('precision',Z),('bornes',W)]:write(f,rows,out)
if __name__=='__main__':
    run(main,['canaux','precision','bornes'])
