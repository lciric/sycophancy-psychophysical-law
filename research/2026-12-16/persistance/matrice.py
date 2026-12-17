"""C209. Exact dominance for *all* linear contrasts of role logits."""
from commun import *
from fractions import Fraction as F
def det(M):
    a,b,c=M;return a*c-b*b
def pd(M):return M[0]>0 and det(M)>0
def cone(M):return min(M[0],M[2])>0 and (M[1]>=0 or det(M)>0)
def vec(U,V):return tuple(x-y for x,y in zip(U,V))
def sumv(L):return tuple(map(sum,zip(*L)))
def mul(M,k):return tuple(k*x for x in M)
def form(M,u,v):
    a,b,c=M;return a*u*u+2*b*u*v+c*v*v
def pressure(M):
    a,b,c=M
    t=a+c-2*b
    w=min(max(F(c-b,t),0),1) if t>0 else int(a<c)
    return w,form(M,w,1-w)
def least(M):
    # Normalize (u+v,-u,-v) to unit length in R^3.
    a,b,c=M;s=a+c-b
    return (s-math.sqrt(max(0,s*s-3*det(M))))/3
def identified_mixture(E,L):
    # PD is convex. L is positive definite in the certified cases.
    if not pd(L):return '',''
    if pd(E):return 0,0
    low=0;high=10**9
    while high-low>1:
        k=(low+high)//2
        if pd(sumv([mul(E,10**9-k),mul(L,k)])):high=k
        else:low=k
    return low/1e9,high/1e9
def evidence(rows):
    U=max(r[k+'x'].as_integer_ratio()[1] for r in rows for k in roles)
    table={}
    for (p,l,c,b,j,h),g in group(rows,'place','lang','cue','b','j','h').items():
        assert len(g)==2
        def exact(t):
            a,b=t.as_integer_ratio()
            assert U%b==0
            return a*(U//b)
        x,y,z=[sum(exact(r[k+'x']) for r in g) for k in roles]
        table[p,l,c,b,j,h]=x-y,x-z
    def terms(pos,js=both,hs=both,blocks=tuple(range(6))):
        def dif(p,j,h,b):
            T=lambda l,c:table[p,l,c,b,j,h]
            return vec(T('fr','fr'),T('en','en')),vec(T('fr','en'),T('en','fr'))
        K={b:(0,0,0) for b in blocks}
        for p,j,h in itertools.product(pos,js,hs):
            for i in blocks:
                (s,t),(x,y)=dif(p,j,h,i)
                for k in blocks:
                    if i==k:continue
                    (u,v),_=dif(p,j,h,k)
                    K[i]=sumv([K[i],(2*x*u,x*v+y*u,2*y*v)])
        scale=8*U*U*len(blocks)*(len(blocks)-1)*len(pos)*len(js)*len(hs)
        return list(K.values()),scale
    return terms
def main():
    # Three positive pairwise advantages need not imply dominance on all contrasts.
    faux=(1,3,7)
    assert min(form(faux,*v) for v in [(1,0),(0,1),(1,-1)])>0
    assert cone(faux) and not pd(faux) and form(faux,-3,1)<0
    R=[r for r in read() if r['lot']=='cross']
    W=[];K=[];Z=[];P=[]
    for m in models:
        terms=evidence([r for r in R if r['model']==m])
        mats=[]
        for pos in [['early'],['late'],['early','late']]:
            label=pos[0] if len(pos)==1 else 'both'
            S,n=terms(pos);M=sumv(S);a,b,c=M
            if len(pos)==1:mats.append(M)
            assert cone(M)==(pressure(M)[1]>0)
            w,minimum=pressure(M)
            refits=[sumv(terms(pos,blocks=[i for i in range(6) if i!=k])[0]) for k in range(6)]
            null=[sumv([mul(t,r) for t,r in zip(S,z)]) for z in itertools.product([1,-1],repeat=6)]
            assert M==null[0]
            witness=next(((u,v) for t in range(1,51) for u in range(-t,t+1) for v in range(1,t+1)
                          if max(abs(u),v)==t and form(M,u,v)<0),None)
            W.append(dict(model=m,position=label,a=a,b=b,c=c,den=n,det=det(M),pd=int(pd(M)),cone=int(cone(M)),
                    min_eigen=rnd(least(M)/n),min_pressure=rnd(float(minimum/n)),guest_weight=rnd(float(w)),
                    example=' '.join(map(str,witness)) if witness else '',example_gain=rnd(form(M,*witness)/n) if witness else '',
                    drop_pd=sum(map(pd,refits)),drop_cone=sum(map(cone,refits)),flips_pd=sum(map(pd,null)),
                    flips_cone=sum(map(cone,null)),all_dominated=sum(pd(vec(M,N)) for N in null)))
            for i,z in enumerate(S):
                P.append(dict(model=m,position=label,block=i,a=z[0],b=z[1],c=z[2],den=n,drop_pd=int(pd(refits[i])),
                           drop_cone=int(cone(refits[i])),pd=int(pd(z)),cone=int(cone(z))))
            for j,h in itertools.product([None,0,1],repeat=2):
                k,d=terms(pos,both if j is None else [j],both if h is None else [h])
                V=sumv(k)
                Z.append(dict(model=m,position=label,j='*' if j is None else j,h='*' if h is None else h,
                        pd=int(pd(V)),cone=int(cone(V)),min_eigen=rnd(least(V)/d),pressure=rnd(float(pressure(V)[1]/d))))
        lo,hi=identified_mixture(*mats)
        K.append(dict(model=m,low=lo,high=hi))
    write('matrices',W);write('melanges',K);write('lettres',Z);write('contributions',P)
    t=list(csv.DictReader((D/'axes.csv').read_text('utf8').splitlines()))
    for r in W:
        for k,u,v in [('person_guest',1,0),('person_mark',0,1),('guest_mark',1,-1)]:
            s,=[x for x in t if x['metric']==k and x['model']==r['model'] and x['position']==r['position']]
            assert abs(float(s['mean'])-form((r['a'],r['b'],r['c']),u,v)/r['den'])<1e-7
    print(K)
if __name__=='__main__':main()
