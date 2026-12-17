"""C215. How much freedom does a rival need? Integer witnesses under separate ordinal maps."""
from ordre215 import *
def rays(p,j):
    return [sum(S[j][k] for k in p[t:]) for t in (1,2,3)]
def possible(p,q,only):
    # Directions in the 2 omitted contrasts. Gaps must all be strictly positive.
    j,k=[i for i in range(3) if i!=only]
    M=[a+[-z for z in b] for a,b in [(rays(p,r),rays(q,r)) for r in (j,k)]]
    V=list(zip(*M))
    for u,v in itertools.product(range(-3,4),repeat=2):
        t=[u*x+v*y for x,y in V]
        if min(t)>=0 and max(t)>0:return 0
    # Explicit strictly positive combination. A failed search is an error, never a proof of absence.
    for N in [3,6,12]:
        W={}
        for d in itertools.product(range(1,N+1),repeat=3):
            a=tuple(dot(r[:3],d) for r in M)
            W[a]=d
        for d in itertools.product(range(1,N+1),repeat=3):
            b=tuple(-dot(r[3:],d) for r in M)
            if b in W:
                assert all(dot(r,W[b]+d)==0 for r in M)
                return 1
    raise AssertionError((p,q,only))
@lru_cache(None)
def options215(p,q):
    u,v,w=[possible(p,q,k) for k in range(3)]
    both=int(cone(p,2)*cone(q,2)>=0)
    assert both>=max(u,v) and min(u,v,w)>=int(p==q)
    return (int(p==q),u,v,w,both)
@lru_cache(None)
def binary215(p,q):
    W=[options215(p,r) for r in orders if list(map(q.__getitem__,r))==sorted(q)]
    return tuple(map(max,zip(*W)))
def shared(x,y):
    # One function for all eight logits. An interaction remains necessary if all nonzero suffixes agree.
    d=defaultdict(int)
    for i,c in enumerate(S[2]):
        d[x[i]]-=c;d[y[i]]+=c
    s=0;z=[]
    for t in sorted(d)[:-1]:
        s-=d[t];z.append(s)
    return int(bool(z) and (min(z)>=0 or max(z)<=0) and any(z))
def classify215(x,y):
    p,q=pattern(x),pattern(y)
    a,b,c,d,e=options215(p,q)
    z,u,v,w,f=binary215(p,tuple(map(sign,y)))
    m=shared(x,y)
    assert 1-e<=m and 1-f==binary(x,y,2)
    return dict(order=a,format=b,vote=c,other=d,either=max(b,c),separate=e,forced=1-e,
       one_scale=m,choice=z,one_choice=max(u,v),two_choice=f)
def main():
    H=[];W=[];Z=[]
    for p,q in itertools.product(orders,repeat=2):
        a,b,c,d,e=options215(p,q)
        Z.append(dict(x=''.join(map(str,p)),y=''.join(map(str,q)),same=a,format=b,vote=c,diagonal=d,separate=e))
    assert len(Z)==576
    for key,x,y in edges():
        r=classify215(x,y)
        H.append(dict(**key,**r))
    for axis in ['evidence','letter','position']:
        G=[v for v in H if v['axis']==axis]
        for (m,l),Q0 in list(group(G,'m','l').items())+[(('all','all'),G)]:
            for tag,Q1 in [('all',Q0),('recall',[v for v in Q0 if v['recall']])]:
                W.append(dict(m=m,l=l,axis=axis,scope=tag,n=len(Q1),**{k:sum(v[k] for v in Q1) for k in r}))
                if m=='all':print(*W[-1].values(),flush=True)
    emit('permutations',Z);emit('effets',H);emit('cout',W)
if __name__=='__main__':main()
