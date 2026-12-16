"""C198. Trades between erasures and replacements. Attack uses a signed coordinate transposition."""
from quart import *
def construct(F,p,s,a=0,b=1):
    C=set(F);n=len(C);l=1<<a;r=1<<b
    assert 0<=a<b<p and 0<=s<n
    def parity(x):return ((x>>a)^(x>>b))&1
    flip=int(2*sum(map(parity,C))>n)
    def f(x):return x^(l+r if parity(x)^flip else 0)
    fixed=sorted(x for x in C if x==f(x))
    single=sorted(x for x in C if f(x) not in C)
    paired=sorted(x for x in C if x<f(x) and f(x) in C)
    h=len(single)
    assert len(fixed)*2>=n and h<=n//2
    if s<h:
        R=C-set(single[:s])
        U=single[s:]
        for x,y in zip(U[::2],U[1::2]):
            R.remove(y);R.add(f(x))
        if len(U)%2:
            R.remove(fixed[0]);R.add(f(U[-1]))
    else:
        take=paired[:(n-s)//2]
        R=set(take+[f(x) for x in take]+fixed[:n-s-2*len(take)])
    assert len(R)==n-s and {f(x) for x in R}==R
    assert len(R-C)==(max(0,h-s)+1)//2
    moves=sum(x!=f(x) for x in R)
    if not moves:assert R<=set(fixed) # rank deficiency
    return dict(a=a,b=b,sign=flip,h=h,added=len(R-C),moves=moves,rows=' '.join(map(str,sorted(R))))
def main(out):
    test=[]
    for p in (2,3,4):
        for n in range(p+1,2**p+1):
            count=rank=0
            for C in combinations(range(2**p),n):
                for s in range(n-p):
                    z=construct(C,p,s)
                    count+=1;rank+=not z['moves']
            test.append(dict(p=p,n=n,tests=count,rank_only=rank))
    write(test,out/'petits_retraits.csv')
    rows=[]
    for x in csv.DictReader((ROOT/'listes.csv').open(encoding='utf8')):
        F=list(map(int,x['catalogue'].split()))
        for s in (0,1,2,4,8):
            w=min((construct(F,7,s,a,b) for a,b in combinations(range(7),2)),
                 key=lambda r:(r['added'],-r['moves'],r['h']))
            rows.append(dict(n=len(F),subset=x['subset'],kind=x['kind'],erased=s,**w))
    write(rows,out/'effacer.csv')
    print('small exhaustive checks',sum(z['tests'] for z in test),'direct attacks',len(rows))
if __name__=='__main__':
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            main(Path(td))
            for f in ('petits_retraits.csv','effacer.csv'):assert (Path(td)/f).read_bytes()==(ROOT/f).read_bytes()
    else:main(ROOT)
