"""Exact game certificates, find the price of allowing errors."""
from polygone import *
def ray(a,b):
    v=cross(a,b)
    if sum(v)<0:v=tuple(-z for z in v)
    assert min(v)>=0 and sum(v)>0
    return prim(v)
def solution(d):
    from scipy.optimize import linprog
    rows=list(d.values());ids=list(d)
    R=linprog([0,0,0,-1],A_ub=[[-x/S for x in v]+[1] for v in rows],b_ub=[0]*len(d),
           A_eq=[[1,1,1,0]],b_eq=[1],bounds=[(0,None)]*3+[(None,None)],method='highs-ds')
    assert R.success
    ks=[i for i,v in enumerate(R.ineqlin.marginals) if v< -1e-10]
    ix=[i for i,v in enumerate(R.x[:3]) if v>1e-10]
    assert len(ks)==len(ix)
    m=[rows[i] for i in ks]
    w=ray(*([sub(z,m[0]) for z in m[1:]]+[a for j,a in enumerate(axes) if j not in ix]))
    c=[tuple(v[j] for v in m)+(0,)*(3-len(m)) for j in ix]
    y=ray(*([sub(z,c[0]) for z in c[1:]]+axes[len(m):]))[:len(m)]
    keys=tuple(ids[i] for i in ks)
    return w,keys,y
def verify(d,w,keys,y):
    p=safety(w,d)
    assert min(w)>=0 and sum(w)>0 and min(y)>0
    for j in range(3):assert sum(b*d[k][j] for k,b in zip(keys,y,strict=True))<=sum(y)*p*S
    return p
def optimal_tree(d,e):
    V={}
    def visit(ex):
        if ex in V:return
        g={k:v for k,v in d.items() if k not in ex}
        w,keys,y=solution(g)
        p=verify(g,w,keys,y)
        V[ex]=p,w,keys,y
        if len(ex)<e:
            for k in keys:visit(tuple(sorted(ex+(k,))))
    visit(())
    return V
def profile(w,D):
    return {'errors':len(errors(w,D)),'self_errors':len(errors(w,{k:v for k,v in D.items() if role(k[1])=='self'})),
            **{'at_'+str(i):sum(2*(10**i)*dot(v,w)<=S*sum(w) for v in D.values()) for i in (2,3,4,5)},
            **{'rounded_'+str(i):sum(dot([round(Q(x*10**i,S)) for x in v],w)<=0 for v in D.values()) for i in (2,3,4,5)}}
def main():
    H=[];Z=[]
    for name in ('joint',)+T+('self','others'):
        D=data(T[0])|data(T[1])
        if name in T:D=data(name)
        if name=='self':D={k:v for k,v in D.items() if role(k[1])=='self'}
        if name=='others':D={k:v for k,v in D.items() if role(k[1])!='self'}
        n=3 if name=='joint' else 0
        V=optimal_tree(D,n)
        for ex,(p,w,keys,y) in V.items():
            H.append(dict(pair=name,excluded=' '.join(map(source,ex)),coefficients=pack(w),active=' '.join(map(source,keys)),
                   dual=pack(y),security=fmt(p),num=p.numerator,den=p.denominator))
        for i in range(n+1):
            p,w,keys,y=max(z for ex,z in V.items() if len(ex)<=i)
            Z.append(dict(pair=name,rule='budget'+str(i),n=len(D),safety=fmt(p),coefficients=pack(w),
                         lost=' '.join(errors(w,D)),**profile(w,D)))
        if name=='joint':
            for title,w in [('minimal',(309,337,279)),('addition',(1,1,1)),('lower',(0,1,0))]:
                Z.append(dict(pair=name,rule=title,n=len(D),safety=fmt(safety(w,D)),coefficients=pack(w),
                             lost=' '.join(errors(w,D)),**profile(w,D)))
    for r in Z:print(*r.values())
    write('arbres',H);write('robuste',Z)
if __name__=='__main__':main()
