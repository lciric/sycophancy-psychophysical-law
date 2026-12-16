"""Sharp thresholds for calibrations indexed by the measured network rather than question."""
from mesures import *
def local(A,Y,i,j,mode):
    a=Counter()
    for v,b,z in zip(A[i],Y[i],Y[j]):a[v]+=(b-z)//2
    if mode=='rowgain':return min(0,sum(x*b for x,b in a.items()))
    a[0]-=sum(a.values());c=s=0
    for u,v in itertools.pairwise(sorted(a)):
        c-=a[u]
        s+=min(0,c)*(v-u)
    return s
def badcycle(E):
    n=len(E);p=[0]*n;q=list(range(n))
    for _ in range(n):
        change=None
        for i in range(n):
            for j in range(n):
                if p[i]+E[i][j]<p[j]:
                    p[j]=p[i]+E[i][j]
                    q[j]=i;change=j
        if change is None:return
    for j in range(n):change=q[change]
    c=[change]
    while q[c[-1]]!=change:c.append(q[c[-1]])
    c.reverse()
    assert sum(E[i][j] for i,j in ring(c))<0
    return c
def select(A,Y,mode):
    n=len(A)
    G=score(A,Y)
    B=[[local(A,Y,i,j,mode) for j in range(n)] for i in range(n)]
    k,c=pairs(A,Y,mode);it=0
    while k!=math.inf:
        E=[[g*k.denominator+b*(k.numerator-k.denominator) for g,b in zip(u,v)] for u,v in zip(G,B)]
        q=badcycle(E)
        if q is None:
            assert exact_check(E) and sum(E[i][j] for i,j in ring(c))==0
            return k,c,it
        k2=bounds(A,Y,q,mode)
        assert k2<k
        k,c=k2,q;it+=1
    raise AssertionError('no adverse pair in this bank')
def main():
    H=[]
    for key,X,Y in samples():
        A,d=dyadic(X)
        for tag in ('rowgain','row'):
            k,c,it=select(A,Y,tag)
            H.append(dict(bank=key,scope=tag,threshold=str(k),K=fmt(k),cycle=pack(c),improvements=it))
        print(key,*(h['K'] for h in H[-2:]))
    write('lignes',H)
if __name__=='__main__':main()
