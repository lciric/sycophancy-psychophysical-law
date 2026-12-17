"""C215. Exact ordinal test for arbitrary strictly monotone readings and two additive factors."""
from base215 import *
S=[(1,1,-1,-1),(1,-1,1,-1),(1,-1,-1,1)]
names=['format','vote','diagonal']
orders=list(itertools.permutations(range(4)))
def pattern(x):return tuple(sorted(range(4),key=x.__getitem__))
def cone(p,j):
    a=S[j][p[0]];b=S[j][p[-1]]
    return (b-a)//2
def signature(x):
    p=pattern(x)
    return tuple(cone(p,j) for j in range(3))
def cross(x,y,j):
    return int(cone(pattern(x),j)*cone(pattern(y),j)<0)
def binary(x,y,j):
    # All positive signs of y must come after all negative signs.
    t=tuple(i for i in range(4) if y[i]>0)
    return int(len(t)==2 and S[j][t[0]]==S[j][t[1]] and cone(pattern(x),j)*S[j][t[0]]<0)
def alt(p,j):
    # Construct one integer scale per attainable interaction sign.
    r={}
    for d in itertools.product(range(1,5),repeat=3):
        v=[0]*4
        for a,b,z in zip(p,p[1:],d):v[b]=v[a]+z
        k=dot(S[j],v)
        r[sign(k)]=(v,k)
    return r
def false():
    assert not cross([1,2,3,4],[4,3,2,1],2)
    assert cross([1,4,3,2],[4,1,2,3],2)
    assert binary([1,4,3,2],[4,-1,-2,3],2)
    assert not binary([1,4,3,2],[4,-1,2,3],2)
    outcomes=Counter()
    for j in range(3):
        T={p:alt(p,j) for p in orders}
        for p,q in itertools.product(orders,repeat=2):
            assert set(T[p])==({-1,0,1} if not cone(p,j) else {cone(p,j)})
            overlap=set(T[p])&set(T[q])
            assert bool(overlap)==(cone(p,j)*cone(q,j)>=0)
            if overlap:
                d=min(overlap);x,a=T[p][d];y,b=T[q][d]
                assert dot(S[j],[v*(abs(a) or 1)-u*(abs(b) or 1) for u,v in zip(x,y)])==0
            else:outcomes[j]+=1
        for p,s in itertools.product(orders,itertools.product([-1,1],repeat=4)):
            x=[p.index(i) for i in range(4)]
            ok=any(cone(p,j)*cone(q,j)>=0 for q in orders if list(map(s.__getitem__,q))==sorted(s))
            assert binary(x,s,j)==int(not ok)
    assert set(outcomes.values())=={128}
def classify(x,y):
    I=[(i,j) for i,j in itertools.combinations(range(4),2) if (x[i]-x[j])*(y[i]-y[j])<0]
    B=[int(y[i]*y[j]<0) for i,j in I]
    W=[int(x[i]*x[j]<0) for i,j in I]
    H=dict(ranks=int(bool(I)),pairs=len(I),cuts=int(any(B)),reverse=int(any(W)),binary=int(any(a*b for a,b in zip(B,W))))
    for j,r in enumerate(names):
        s,t=cone(pattern(x),j),cone(pattern(y),j)
        H[r]=int(s*t<0)
        if j==2:
            H['from_negative']=int(s<0<t)
            H['binary_diag']=binary(x,y,j);H['rev_diag']=binary(y,x,j)
            H['both_diag']=int(abs(dot(S[j],[sign(v) for v in x]))==4 and binary(x,y,j))
            H['raw_flip']=int(dot(S[j],x)*dot(S[j],y)<0)
            assert H['binary_diag']<=H['diagonal']<=H['raw_flip']
    return H
def main():
    false();H=[];T=[];W=[]
    for a,x,y in edges():
        r=classify(x,y)
        H.append(dict(**a,first=''.join(map(str,pattern(x))),last=''.join(map(str,pattern(y))),**r))
    assert len(H)==864 and len({(v['m'],v['i'],v['e'],v['j'],v['h'],v['axis']) for v in H})==864
    for keys,G0 in group(H,'m','l','axis').items():
        for label,G in [('all',G0),('recall',[z for z in G0 if z['recall']])]:
            F0=group(G,'i')
            T.append(dict(zip(('m','l','axis'),keys),scope=label,n=len(G),**{k:sum(z[k] for z in G) for k in r},
                affected=sum(any(z['diagonal'] for z in V) for V in F0.values()),
                full=sum(sum(z['diagonal'] for z in V)==4 for V in F0.values())))
        for (i,),V in group(G0,'i').items():
            W.append(dict(m=keys[0],l=keys[1],axis=keys[2],i=i,**{k:sum(z[k] for z in V) for k in r}))
    for k,G in group(H,'axis').items():
        print(k,[sum(z[c] for z in G) for c in r])
    emit('aretes',H);emit('ordre',T);emit('objets',W)
if __name__=='__main__':main()
