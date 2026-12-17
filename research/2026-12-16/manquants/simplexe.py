"""C212. Exact certificate for the sensitivity of 17 conflicting comparisons."""
from base212 import *
def inverse(M):
    n=len(M)
    T=[[F(x) for x in r]+[F(i==j) for j in range(n)] for i,r in enumerate(M)]
    for k in range(n):
        pos=next(i for i in range(k,n) if T[i][k])
        T[k],T[pos]=T[pos],T[k];a=T[k][k]
        T[k]=[x/a for x in T[k]]
        for j in range(n):
            if k!=j and T[j][k]:
                c=T[j][k];T[j]=[x-c*y for x,y in zip(T[j],T[k])]
    return [r[n:] for r in T]
def radius(H):
    n=len(H)
    assert n==17
    C=inverse(list(zip(*H))+[[1]*n])
    assert min(z[-1] for z in C)>0
    d,i=min((z[-1]/sum(map(abs,z[:-1])),j) for j,z in enumerate(C))
    x=[-sign(b)*d for b in C[i][:-1]]
    w=[sum(a*b for a,b in zip(z,x+[1])) for z in C]
    assert w[i]==0 and min(w)>=0 and sum(w)==1
    assert all(sum(a*b for a,b in zip(w,v))==t for v,t in zip(zip(*H),x))
    assert all(sum(a*b for a,b in zip(z[:-1],v))+z[-1]==(i0==j) for i0,z in enumerate(C) for j,v in enumerate(H))
    return d/2,i,' '.join(str(sign(b)) for b in x)
def comparisons():
    for r in fetch('opposition'):
        if r['result']!='collision':continue
        a,b=int(r['a']),int(r['b'])
        yield r['models'],str(a)+str(b),a,b,[tuple(map(int,t.split('.'))) for t in r['support'].split()]
    for r in fetch('unlot'):
        if r['state']!='collision' or r['kind']=='constructed':continue
        g=list(map(int,r['optimizer']));L=list(map(int,r['positions'].split()))
        yield r['kind'],r['j'],0,3,[(int(i),g[i],g[i^9]) for i in weak[L]]
def main():
    H=[]
    for tag,code,a,b,T in comparisons():
        mask=(1<<a)|(1<<b)
        V=[[F(x)-F(y) for x,y in zip(banks()[u]['A'][i],banks()[v]['A'][i^mask])] for i,u,v in T]
        r,j,s=radius(V)
        single=int(len({i for i,u,v in T})==len(T))
        H.append(dict(models=tag,detail=code,single=single,critical=r,approx=round(float(r),12),facet=j,signs=s))
        print(tag,code,single,float(r))
    emit('simplexe',H)
if __name__=='__main__':main()
