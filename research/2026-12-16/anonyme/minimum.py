"""C196. Exact certificates for rigid catalogues. Python standard library only."""
import itertools as it
import sys,math,csv,tempfile,random
from pathlib import Path
from fractions import Fraction as F
HERE=Path(__file__).resolve().parent
def rank(rows):
    B={}
    for row in rows:
        a=list(row)
        for j,b in sorted(B.items()):
            if a[j]:a=[x*b[j]-y*a[j] for x,y in zip(a,b)]
        if any(a):B[next(j for j,x in enumerate(a) if x)]=a
    return len(B)
def inverse(A):
    n=len(A)
    B=[list(map(F,row))+[F(i==j) for j in range(n)] for i,row in enumerate(A)]
    for j in range(n):
        k=next((k for k in range(j,n) if B[k][j]),None)
        if k is None:return
        B[j],B[k]=B[k],B[j]
        B[j]=[x/B[j][j] for x in B[j]]
        for k in range(n):
            if k!=j and B[k][j]:B[k]=[x-B[k][j]*y for x,y in zip(B[k],B[j])]
    return [r[n:] for r in B]
def dot(x,y):return sum(u*v for u,v in zip(x,y))
def model(p,codes):
    return [[1]+[i>>j&1 for j in range(p)] for i in codes]
def projector(p,codes):
    X=model(p,codes)
    A=list(zip(*X))
    B=inverse([[dot(x,y) for y in A] for x in A])
    if not B:return
    d=math.lcm(*(x.denominator for row in B for x in row))
    T=[[int(d*x) for x in row] for row in B]
    Z=[[dot(a,b) for b in T] for a in X]
    H=[[dot(a,b) for b in X] for a in Z]
    assert H==list(map(list,zip(*H))) and [[dot(a,b) for b in A] for a in H]==[[d*v for v in x] for x in X]
    return H
def automorphism(H):
    n=len(H)
    sig=[(H[i][i],tuple(sorted(H[i]))) for i in range(n)]
    choices=[[j for j in range(n) if sig[j]==sig[i]] for i in range(n)]
    order=sorted(range(n),key=lambda i:len(choices[i]))
    def walk(known):
        if len(known)==n:
            if any(i!=j for i,j in known.items()):return tuple(known[i] for i in range(n))
            return
        i=order[len(known)]
        for j in choices[i]:
            if j in known.values():continue
            if all(H[i][k]==H[j][v] for k,v in known.items()):
                z=walk({**known,i:j})
                if z:return z
    return walk({})
def circuit(c):
    n=len(c);p=n-2
    assert len(set(c))==n and sum(c)==0 and sorted(c)!=sorted(-x for x in c)
    B=[[1]*n]
    for k in range(1,2**n):
        x=[k>>j&1 for j in range(n)]
        if dot(x,c)==0 and rank(B+[x])>len(B):B.append(x)
        if len(B)==n-1:break
    if len(B)!=n-1:return
    codes=[sum(b[i]<<j for j,b in enumerate(B[1:])) for i in range(n)]
    assert len(set(codes))==n
    H=projector(p,codes)
    assert H and automorphism(H) is None
    return codes
C6=(-6,-5,-2,-1,2,3,4,5)
C7=(-6,-5,-4,-3,1,2,4,5,6)
def classify(p):
    # Hadamard bound on the signed cofactors in a (0,1) design with intercept.
    b=math.isqrt((p+1)**(p+1)//4**p);m=0
    for c in it.combinations(range(-b,b+1),p+2):
        if sum(c) or sorted(c)==sorted(-x for x in c):continue
        m+=1
        assert circuit(c) is None
    return b,m
def low(p):
    N=2**p
    # Full span needs all p directions. Every nontrivial cube symmetry
    # preserving the catalogue then moves at least one of its rows.
    actions=[]
    for perm in it.permutations(range(p)):
        for t in range(N):
            v=tuple(t^sum(((i>>j)&1)<<k for k,j in enumerate(perm)) for i in range(N))
            if v!=tuple(range(N)):actions.append(v)
    assert len(set(actions))==N*math.factorial(p)-1
    for m in range(p+3,N+1):
        examined=0;free=0
        for tail in it.combinations(range(1,N),m-1):
            ids=(0,)+tail;T=set(ids);examined+=1
            if any(all(v[i] in T for i in ids) for v in actions):continue
            free+=1
            H=projector(p,ids)
            if H and automorphism(H) is None:
                print('Witness',p,m,ids,examined,free);return ids
        print('Exhausted',p,m,examined,free)
def small5():
    rng=random.Random(196)
    for k in range(1000):
        ids=[0]+sorted(rng.sample(range(1,32),7))
        H=projector(5,ids)
        if H and automorphism(H) is None:return ids
    raise AssertionError('No witness in 1000 draws')
def main(out):
    assert automorphism(projector(3,[0,1,2,4])) is not None
    assert projector(3,[0,1,2,3]) is None
    examples=[]
    for p in (1,2,3,4,5):
        b,m=classify(p)
        w=low(p) if p<5 else small5()
        print(p,b,m,w)
        examples.append((p,w,'',b,m))
    for p,c in ((6,C6),(7,C7)):
        ids=circuit(c)
        assert ids
        examples.append((p,ids,' '.join(map(str,c)),None,None))
        print(p,ids)
        for j in range(3):
            s=sum(x for x in c if x>0)
            a=c+(s,-s)
            assert len(set(a))==len(a) and sorted(a)!=sorted(-x for x in a)
            B=list(zip(*model(p,ids)))
            R=[list(x)+[0,0] for x in B]+[[0]*len(c)+[1,1],[int(x>0) for x in c]+[0,1]]
            assert all(dot(v,a)==0 for v in R) and rank(R)==len(a)-1
            R[0]=[1]*len(a)
            ids=[sum(b[i]<<j for j,b in enumerate(R[1:])) for i in range(len(a))]
            p+=2;c=a
            assert automorphism(projector(p,ids)) is None
    with (out/'minimum.csv').open('w',newline='',encoding='utf8') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['p','min_full_rank','codes','coefficients','bound','cofactor_lists'])
        for p,w,c,b,m in examples:writer.writerow([p,len(w) if w else 'none',' '.join(map(str,w or [])),c,b,m])
if __name__=='__main__':
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            main(Path(td))
            assert (Path(td)/'minimum.csv').read_bytes()==(HERE/'minimum.csv').read_bytes()
    else:main(HERE)
