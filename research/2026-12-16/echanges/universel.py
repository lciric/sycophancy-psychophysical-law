"""Constructive theorem for every intermediate partition. Only Python exact fractions."""
from base import *
from math import comb
def parts(a):
    if not a:
        yield ();return
    f,*b=a
    for p in parts(b):
        yield (1<<f,)+p
        for j in range(len(p)):yield p[:j]+(p[j]|1<<f,)+p[j+1:]
def rest(p,i,j):
    return [s&~(1<<i|1<<j) for s in p if s&~(1<<i|1<<j)]
def exchange(y,p,i,j):
    blocks=rest(p,i,j)
    k=len(blocks)
    return sum(Q(sum(y[sum(s)+(1<<i)]-y[sum(s)+(1<<j)] for s in itertools.combinations(blocks,b)),
                 (k+1)*comb(k,b)) for b in range(k+1))
def witness(n,p):
    A=next(s for s in p if s.bit_count()>=2)
    inner=[i for i in range(n) if A>>i&1]
    outer=[i for i in range(n) if i not in inner]
    if len(inner)==2:
        i,k=outer[:2];j,h=inner
        S=(1<<i)|(1<<h)
    else:
        i,j=inner[:2];k=outer[0]
        S=A^(1<<j)
    m=len(rest(p,i,j))
    # These three impulses are supplemented by an increasing function of cardinality.
    u={1<<k:1,1<<j:2,S:3*m}
    y=[x.bit_count()*(3*m+1)+u.get(x,0) for x in range(2**n)]
    assert all(y[x]<y[x|1<<a] for x in range(2**n) for a in range(n) if not x>>a&1)
    for a,b in [(i,j),(j,k),(k,i)]:assert exchange(y,p,a,b)==Q(1,1+len(rest(p,a,b)))
    return i,j,k,m,S,y
def main():
    H=[]
    for n in range(4,8):
        count=0
        for p in parts(tuple(range(n))):
            if len(p) in (1,n):continue
            i,j,k,m,S,y=witness(n,p)
            if not count:H.append(dict(n=n,p=' '.join(map(str,p)),i=i,j=j,k=k,m=m,S=S,values=' '.join(map(str,y))))
            count+=1
        print(n,count)
        assert count=={4:13,5:50,6:201,7:875}[n]
    write('universel',H)
if __name__=='__main__':main()
