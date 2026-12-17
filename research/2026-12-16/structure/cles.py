"""C215. Four exact or seven error-correcting anchor labels for an unlabelled six-cube."""
from base215 import *
from operator import xor
def design(n):
    if n==4:return [2*j for j in range(1,7)]
    if n==7:return [sum(((i&j).bit_count()%2)<<k for k,i in enumerate(range(1,8))) for j in range(1,7)]
    raise ValueError()
def tables(n):
    W=design(n)
    rows=[tuple((v>>k)&1 for v in W) for k in range(n)]
    assert len(set(rows))==n
    full=(1<<n)-1;codes=[0]+W
    C=[(z^(a*full),i,a) for i,z in enumerate(codes) for a in range(2)]
    dist=min((a[0]^b[0]).bit_count() for a,b in itertools.combinations(C,2))
    assert dist=={4:1,7:3}[n]
    return rows,[[v for v in C if (v[0]^x).bit_count()<=(n==7)] for x in range(1<<n)]
def fit(V,answers,n):
    idx,lookup=tables(n)
    order={p:i for i,p in enumerate(V)}
    chosen=[order[p] for p in idx]
    words=[sum(((a>>j)&1)<<i for i,a in enumerate(answers)) for j in range(7)]
    K=[]
    for z in words:
        if len(lookup[z])!=1:return None
        K.append(lookup[z][0])
    if len(set(j for _,j,c in K))!=7:return None
    return [sum((c^(p[j-1] if j else 0))<<k for k,(_,j,c) in enumerate(K)) for p in V]
def same(V,Y):
    return sum(sum(u!=v for u,v in zip(V[i],V[j]))!=(Y[i]^Y[j]).bit_count() for i,j in itertools.combinations(range(64),2))
def trials(V,Y,n):
    order={p:i for i,p in enumerate(V)}
    idx,L=tables(n)
    chosen=[order[p] for p in idx]
    answers=[Y[i] for i in chosen]
    Z=fit(V,answers,n)
    # Checking every possible changed word of every label column proves simultaneous correction
    # because each of the seven output coordinates is decoded independently.
    if n==7 and Z==Y:
        for j in range(7):
            x=sum(((a>>j)&1)<<i for i,a in enumerate(answers))
            assert all(L[x]==L[x^(1<<i)] for i in range(7))
    return dict(n=n,rows=' '.join(map(str,chosen)),labels=' '.join(map(str,answers)),abstain=int(Z is None),
          correct=0 if Z is None else sum(a==b for a,b in zip(Z,Y)),whole=int(Z==Y))
def count(n):
    A=[i for i in range(1<<n) if (i&1)==0 and min(i.bit_count(),n-i.bit_count())>=(3 if n==7 else 1)]
    def walk(H,S):
        if len(S)==6:
            assert len({tuple((u>>j)&1 for u in S) for j in range(n)})==n
            return 1
        z=0
        for i,k in enumerate(H):
            if len(H)-i+len(S)<6:break
            W=[v for v in H[i+1:] if min((k^v).bit_count(),n-(k^v).bit_count())>=(3 if n==7 else 1)]
            z+=walk(W,S+[k])
        return z
    a=walk(A,[]);b=a*math.factorial(6)*2**6;c=math.prod(range(65-n,65))
    return dict(n=n,sets=a,good=b,possible=c,prob=F(b,c),decimal=rnd(b/c))
def main():
    H=[];W=[]
    for n in [4,7]:
        v=count(n);W.append(v);print(v,flush=True)
    assert W[0]['sets']==7 and W[1]['sets']==210
    X=list(itertools.product([0,1],repeat=6));Y=[sum(a<<i for i,a in enumerate([1]+list(p))) for p in X]
    assert trials(X,Y,7)['whole']
    # False label control. Only the held-out policy keys are corrupted.
    U0=Y.copy();U0[-1],U0[-2]=U0[-2],U0[-1]
    assert not trials(X,U0,4)['whole']
    for k,G in group(fetch('sommets'),'model','face').items():
        V=[tuple(map(int,r['predicted'])) for r in G];Y=[int(r['truth']) for r in G]
        assert len(set(V))==len(set(Y))==len(G)==64
        assert [int(r['row']) for r in G]==list(range(64))
        d=same(V,Y)
        for n in (4,7):
            z=trials(V,Y,n)
            assert z['whole']==int(d==0)
            H.append(dict(model=k[0],face=k[1],disagreements=d,**z))
    emit('cles',H);emit('hasard',W)
if __name__=='__main__':main()
