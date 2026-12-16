"""C201. Rational checks at three temperatures and all common concave odd calibrations."""
from ordre import collections,sharp
from mesures import *
from functools import lru_cache

@lru_cache(None)
def prob(x):
    # Return rational endpoints entirely enclosing tanh(x/2), via an exact positive Taylor series.
    if x<0:
        l,h=prob(-x)
        return -h,-l
    if not x:return Q(0),Q(0)
    k=0
    while x>1:x=x/2;k+=1
    t=lo=Q(1)
    for n in range(1,19):
        t=t*x/n;lo+=t
    hi=lo+t*x/19*20/19
    # Outward rounding to a fixed denominator before each square keeps integers short.
    d=2**90
    a=lo*d//1;b=-((-hi*d)//1)
    for _ in range(k):a=a*a//d;b=(b*b+d-1)//d
    return Q(a-d,a+d),Q(b-d,b+d)
def eval_sig(x,k):
    lo,hi=zip(*(prob(v*k) for v in x))
    s=sum(lo)/len(x);t=sum(hi)/len(x)
    assert sg(s)==sg(t) and s!=0
    return sg(s),min(abs(s),abs(t))
def clipped(x):
    base=sum(x)
    assert base>0
    U=sorted(set(abs(v) for v in x if v))
    val=[sum(sg(v)*min(abs(v),u) for v in x) for u in U]
    w=min(val)
    return (1-base/w if w<0 else None),U[val.index(w)],w
def toy():
    a=[Q(9),Q(-3),Q(-3),Q(1)]
    assert clipped(a)[0]==3
    assert eval_sig(a,1)[0]<0
    assert clipped([Q(5),Q(-4),Q(2),Q(-1)])[0] is None
def main():
    toy()
    Z=[];T=iter(read('stabilite'))
    for a,m,l,H in collections():
        for i,x in enumerate(H):
            for group,U in [('all',range(8)),('plus',[0,2,5,7]),('minus',[1,3,4,6])]:
                t=next(T)
                assert [t[k] for k in ('study','model','language','unit','group')]==[a,m,l,str(i),group]
                y=[Q(x[k])*parity(k) for k in U]
                assert Q(t['exact'])==sum(y)/len(y)
                k,point,z=clipped(y)
                q=t['K_odd_exact']
                if k is not None:assert q!='None' and Q(q)<=k
                r=dict(study=a,model=m,language=l,unit=i,group=group,K='inf' if k is None else fmt(k),
                    K_exact=str(k),point=str(point),min_sum=str(z))
                for name,p in [('half',Q(1,2)),('prob',Q(1)),('twice',Q(2))]:
                    sign,minimum=eval_sig(y,p)
                    assert sign==sg(float(t[name]))
                    r[name]=sign;r[name+'_min']=fmt(minimum)
                Z.append(r)
    assert next(T,None) is None
    write('saturation',Z)
    for scope in ('all','planes'):
        W=[r for r in Z if (r['group']=='all')==(scope=='all')]
        print(scope,len(W),'universal under saturation',sum(r['K']=='inf' for r in W),
           'min absolute',min(float(r[k+'_min']) for r in W for k in ['half','prob','twice']))
        for r in W:
            if r['K']!='inf':print(*list(r.values())[:6])
if __name__=='__main__':main()
