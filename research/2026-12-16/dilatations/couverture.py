"""An exact lower certificate for simultaneous losses against transpositions only."""
from mesures import *
def grid(samples,mode):
    d=max(e for X,e,Y in samples.values())
    return d,{k:([[v*(d//e) for v in x] for x in A],Y) for k,(A,e,Y) in samples.items()}
def sums(X,mode,C):
    # Return unnormalized coefficients for successive slope intervals.
    S=[];U=set()
    for k,i,j in C:
        p=Counter()
        for v,s,a,b in cycle_terms(*X[k],(i,j)):
            if mode=='odd':s*=1 if v>=0 else -1;v=abs(v)
            p[v]+=s
        p[0]-=sum(p.values())
        U.update(p);S.append(p)
    z=sorted(U);D=[]
    for p in S:
        a=[];t=0
        for u,v in itertools.pairwise(z):
            t-=p[u];a.append(t*(v-u))
        D.append(a)
    return z,D
def ratio(v):
    den=-sum(min(x,0) for x in v)
    return 1+Q(sum(v),den) if den else math.inf
def combine(D,w):
    return [sum(x*v for x,v in zip(row,w,strict=True)) for row in zip(*D)]
def core(mode):
    a=('smol_adam_83_36',14,26)
    b=('smol_adam_31_36',13,26) if mode=='common' else ('third_adam_31_36',3,18)
    return a,b
def exclusions(X,mode,K):
    keys=set()
    for r in read('obstacles'):
        if r['mode']!=mode:continue
        P=parse(r['swaps']);c=[(k,i,j) for k,i,j in zip(r['banks'].split(),P[::2],P[1::2],strict=True)]
        w=parse(r['multipliers']);assert min(w)>0
        p=ratio(combine(sums(X,mode,c)[1],w))
        assert str(p)==r['bound']
        if p>=K:keys.add(tuple(c))
    return keys
def possible(X,mode,K):
    out={}
    for k,(A,Y) in X.items():
        out[k]=[(k,i,j) for i,j in itertools.combinations(range(36),2) if bounds(A,Y,(i,j),mode)<K]
    return out
def forced(X,mode,K):
    opts=possible(X,mode,K)
    keys=sorted([k for k in X if 'adam' in k],key=lambda k:len(opts[k]))
    avoid=exclusions(X,mode,K)
    c=core(mode)
    def visit(a):
        if all(r in a for r in c):return 0
        if any(all(r in a for r in g) for g in avoid):return 0
        if len(a)==len(keys):
            if not example:example.extend(a)
            return 1
        return sum(visit(a+[r]) for r in opts[keys[len(a)]])
    example=[]
    left=visit([])
    print(mode,fmt(K),'uncovered',left,example)
    return opts,left
def add_weight(Z,Q0):
    # Dual lower bound when a third positive weight is arbitrary.
    grid={(1,0)}|{(abs(y)//math.gcd(x,y),abs(x)//math.gcd(x,y)) for x,y in zip(Z,Q0) if x*y<0}
    return max((ratio([a*x+b*y for x,y in zip(Z,Q0)]),a,b) for a,b in grid)
def stats(X,mode,K):
    opts,miss=forced(X,mode,K)
    C=core(mode)
    B={}
    for k in opts:
        if 'sgd' not in k:continue
        z=[]
        for r in opts[k]:
            _,(a,b,d)=sums(X,mode,(*C,r))
            w,t,u=add_weight([x+y for x,y in zip(a,b)],d)
            if w<K:z.append((w,r))
        B[k]=sorted(z)
        print(k,'survivors',len(z),min(z,default='-'))
    return B
def main():
    dataset={k:(*dyadic(X),Y) for k,X,Y in samples()}
    for mode,price in [('common',Q(3510489,26741)),('odd',Q(539))]:
        d,X=grid(dataset,mode)
        B=stats(X,mode,price)
        if mode!='odd':continue
        C=core(mode)
        Z=[]
        for (u,p),(v,q) in itertools.product(B['pythia_sgd_31_36'],B['pythia_sgd_83_36']):
            _,(a,b,h,g)=sums(X,mode,(*C,p,q))
            s=[x+y for x,y in zip(a,b)]
            # Restrict the dual to equal weights on the core.
            c={(m,n,j) for m in (1,2) for n in range(10) for j in range(10)}
            best=max((ratio([r*i+u*x+v*y for i,x,y in zip(s,h,g)]),r,u,v) for r,u,v in c)
            Z.append((max(u,v,best[0]),p,q,best[1:]))
        print('Pythia joint',len(Z),sorted(Z)[:3])
if __name__=='__main__':main()
