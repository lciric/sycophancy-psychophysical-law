"""Check the contribution identity over all 256 response tables."""
from base import *
def contributions(y):
    a=[0]*3
    for p in itertools.permutations(range(3)):
        u=0
        for j in p:
            b=u|1<<j
            a[j]+=y[b]-y[u]
            u=b
    assert sum(a)==6*(y[7]-y[0])
    return [Q(v,6) for v in a]
def main():
    H=[];Z=defaultdict(set)
    assert [indicators(*(1,)*j,0,*(1,)*(5-j)) for j in range(6)]==[(0,0,0,0),(1,0,0,0),(1,0,0,0),(1,1,0,0),(1,1,0,0),(1,1,1,0)]
    assert indicators(1,1,1,1,1,1)==(1,1,1,1)
    for y in itertools.product(range(2),repeat=8):
        p,m,i=contributions(y)
        a,b=y[1]-y[2],y[5]-y[6]
        assert 2*(p-m)==a+b and a*(p-m)>=0
        Z[y[1],y[2],y[7]].add(p-m)
        H.append(dict(values=code(y),p=str(p),m=str(m),i=str(i),D0=a,D1=b,diff=str(p-m)))
    assert all(v=={Q(p-m+d,2) for d in (-1,0,1)} for (p,m,f),v in Z.items())
    print('failed equality',sum(r['D0']!=r['D1'] for r in H),len(Z))
    write('univers',H)
if __name__=='__main__':main()
