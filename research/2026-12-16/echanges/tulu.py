"""Reproduce the observed contrasts, their sharp logical bounds and sensitivity to the gates."""
from base import *
from math import factorial as fac
def rec(H,b):
    by=defaultdict(dict)
    for r in H:
        if r['bank']==b:by[r['item'],r['badpos'],r['code']][r['coalition']]=r
    assert len(by)==(32 if b=='cards' else 48) and all(set(t)==set('PMF') for t in by.values())
    return by
def views(Z):
    yield 'all',[[k] for k in Z]
    for j in (0,1):
        yield 'code'+str(j),[[k] for k in Z if k[2]==j]
        yield 'position'+str(j),[[k] for k in Z if k[1]==j]
    yield 'both_codes',[[(i,h,0),(i,h,1)] for i,h,j in Z if j==0]
    yield 'object',[[k for k in Z if k[0]==i] for i in sorted({k[0] for k in Z})]
def results(z,V,t):
    b=[tuple(int(all(z[k][c][t] for k in group)) for c in 'PMF') for group in V]
    p,m,f=map(sum,zip(*b))
    a=sum(x>y for x,y,v in b)
    r=sum(x<y for x,y,v in b)
    n=len(V);delta=p-m
    assert delta==a-r
    return dict(n=n,P=p,M=m,F=f,only_P=a,only_M=r,absent=0,diff=delta,
        lower=str(Q(delta-n,2*n)),upper=str(Q(delta+n,2*n)),
        needs_equal=abs(delta),needs_reverse=(abs(delta)+1 if abs(delta)<n else 'inf'),
        discord_min=str(Q(-r,n)),discord_max=str(Q(a,n)))
def effects(z):
    H=[]
    names=['neutral','own_true','guest','mark','recall']
    def barrier(r,j):return int(r[names[j]]=='1111') if j==4 else r[names[j]]
    for n in (4,5):
        d={}
        for mask in range(2**n):
            def ok(r):return r['error']*all(barrier(r,j) for j in range(n) if mask>>j&1)
            d[mask]=sum(ok(row['P'])-ok(row['M']) for row in z.values())
        u=[]
        for j in range(n):
            x=Q()
            for mask in d:
                if mask>>j&1:continue
                k=mask.bit_count()
                x+=Q(fac(k)*fac(n-1-k),fac(n))*(d[mask|1<<j]-d[mask])
            u.append(x)
            H.append(dict(depth=n,condition=names[j],before=d[0],after=d[2**n-1],contribution=str(x),
                          solo=d[1<<j],omit=d[(2**n-1)^(1<<j)]))
        assert sum(u)==d[2**n-1]-d[0]
    return H
def sensitivity(z,b):
    # Reweight by objects and by blocks of reused pairs of names. No sampling law assumed.
    for block in (1,4 if b=='cards' else 2):
        N=len(z);p=defaultdict(list)
        for k,r in z.items():
            p[k[0]//block].append([r['P'][s]-r['M'][s] for s in ('error','specific','roles')])
        vals=[list(map(sum,zip(*v))) for v in p.values()]
        full=list(map(sum,zip(*vals)))
        for j,y in enumerate(('error','specific','roles')):
            t=full[j];g=[v[j] for v in vals]
            yield dict(block=block,endpoint=y,n=N,groups=len(g),num=t,positive=sum(v>0 for v in g),
                 neg=sum(v<0 for v in g),zero=g.count(0),leave_min=min(t-v for v in g),leave_max=max(t-v for v in g))
def main():
    H=extract()
    assert not sum(r['absent'] for r in H)
    J=[];C=[];S=[]
    for b in ('cards','fr','en'):
        z=rec(H,b)
        for v,V in views(z):
            for t in ('error','switch','specific','roles'):
                a=results(z,V,t)
                J.append(dict(bank=b,view=v,metric=t,**a))
                if v in ('all','both_codes'):print(b,v,t,*(a[k] for k in ('P','M','F','only_P','only_M','lower','upper')))
        C.extend(dict(bank=b,**r) for r in effects(z))
        S.extend(dict(bank=b,**r) for r in sensitivity(z,b))
    write('comparaisons',J);write('filtres',C);write('retraits',S)
if __name__=='__main__':main()
