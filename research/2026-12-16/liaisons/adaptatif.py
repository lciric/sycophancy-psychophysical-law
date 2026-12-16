"""C201. Exact worst-case budget for rank-only adaptive trees on a finite labelled support."""
from ordre import collections
from mesures import *
def budget(data,anchor):
    n=len(data);p=len(data[0][0]);V=range(p)
    full=(1<<n)-1
    pos=sum(1<<j for j,(x,y) in enumerate(data) if y>0)
    partitions={}
    for i in V:
        for j in range(-int(anchor),p):
            if i==j:continue
            u=[0,0,0]
            for k,(x,y) in enumerate(data):
                z=sg(x[i]-(x[j] if j>=0 else 0))
                u[z+1]|=1<<k
            assert sum(u)==full
            partitions[i,j]=tuple(v for v in u if v)
    def both(M):return bool(M&pos and M&~pos)
    def split(M,S,i):
        H=[M]
        for j in range(-int(anchor),p):
            if j<0 or (S>>j)&1:
                H=[r&t for r in H for t in partitions[i,j] if both(r&t)]
                if not H:break
        return sorted(H,key=int.bit_count,reverse=True)
    records=[]
    @lru_cache(None)
    def win(M,S,d):
        if not both(M):return True
        if not d:return False
        for i in V:
            if S>>i&1:continue
            if all(win(C,S|1<<i,d-1) for C in split(M,S,i)):return True
        return False
    for d in range(p+1):
        if win(full,0,d):
            records.append((d,True,win.cache_info().currsize));return d,records
        records.append((d,False,win.cache_info().currsize))
    return -1,records
def main():
    fake=[([1,1],1),([1,1],-1)]
    assert budget(fake,True)[0]==-1
    toy=[([1,-1],1),([-1,1],-1)]
    assert budget(toy,True)[0]==1 and budget(toy,False)[0]==2
    assert budget([([1,2],1),([2,4],-1)],True)[0]==-1
    Z=defaultdict(list)
    for a,m,l,H in collections():
        for v in H:
            for i in range(8):
                Z[a].append(([v[i^j] for j in range(8)],parity(i)))
    V=[]
    for a,X in [('C176',Z['C176']),('C169',Z['C169']),('joint',Z['C176']+Z['C169'])]:
        for zero in (False,True):
            d,L=budget(X,zero)
            print(a,zero,d,L[-1],flush=True)
            V.extend(dict(study=a,zero=int(zero),n=len(X),budget=k,perfect=int(q),states=h,minimum=d) for k,q,h in L)
    write('adaptation',V)
if __name__=='__main__':main()
