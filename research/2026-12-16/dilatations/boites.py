"""Exact ambiguity versus the best distinguishable subset under positive slope constraints."""
from confondre import *
from functools import lru_cache
def digits(u):
    while u:
        x=u&-u;yield x.bit_length()-1;u^=x
def graph(A,odd):
    S=[shape(x,odd) for x in A]
    e=defaultdict(list)
    for i,j in itertools.combinations(range(len(A)),2):
        a,b=S[i],S[j]
        if a[0]==b[0]:e[distort(a[1],b[1])].append((i,j))
    return e
def independent(V):
    @lru_cache(None)
    def f(z):
        if not z:return 0
        i=max(digits(z),key=lambda j:(z&V[j]).bit_count())
        a=f(z&~V[i])|(1<<i)
        if a.bit_count()>=z.bit_count()-1 or z&V[i]==1<<i:return a
        b=f(z^(1<<i))
        return max(a,b,key=int.bit_count)
    return f((1<<len(V))-1)
def cliques(V):
    def grow(a,q,b):
        if not q:
            if not b:yield a
            return
        pivot=max(digits(q|b),key=lambda i:(q&V[i]).bit_count())
        for j in digits(q&~(V[pivot]^(1<<pivot))):
            t=1<<j
            yield from grow(a|t,(q^t)&V[j],b&V[j])
            q^=t;b|=t
    return list(grow(0,(1<<len(V))-1,0))
def color(V):
    Q0=cliques(V)
    by=[[s for s in Q0 if s>>i&1] for i in range(len(V))]
    @lru_cache(None)
    def f(z):
        if not z:return ()
        i=min(digits(z),key=lambda i:len(by[i]))
        picks=sorted(set(z&t for t in by[i]),key=int.bit_count,reverse=True)
        a=[]
        for t in picks:
            if not any(t&b==t for b in a):a.append(t)
        return min(((t,)+f(z^t) for t in a),key=len)
    return f((1<<len(V))-1)
def solve(A,odd):
    events=graph(A,odd)
    V=[1<<i for i in range(len(A))]
    for k in sorted({Q(1)}|set(events)):
        for i,j in events[k]:
            V[i]|=1<<j;V[j]|=1<<i
        yield k,independent(V),color(V)
def fixtures():
    assert independent([19,7,14,28,25]).bit_count()==2 and len(color([19,7,14,28,25]))==3
    assert len(color([7,7,7]))==1 and independent([1,2,4])==7
def main():
    H=[]
    fixtures()
    for key,X,Y in samples():
        A,d=dyadic(X)
        for odd in (0,1):
            last=None
            for k,v,c in solve(A,odd):
                z=v.bit_count(),len(c)
                if z!=last:
                    H.append(dict(bank=key,odd=odd,threshold=str(k),K=fmt(k),packing=z[0],colors=z[1],
                                  points=v,partition=pack(c)))
                    last=z
            print(key,odd,last,sum(1 for r in H if r['packing']!=r['colors']))
    write('frontiere',H)
if __name__=='__main__':main()
