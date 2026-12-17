"""C209. Simultaneous reversal for every convex mixture of the two comparison roles."""
from commun import *
from fractions import Fraction as F
def value(q,x):return q[0]+x*(q[1]+x*q[2])
def bracket(q):
    a,b,c=q
    assert a>0 and b<0 and c>0
    z=-b/(2*c)
    assert value(q,z)<0 and value(q,16)>0 and 0<z<16
    L=[];R=[]
    for i,j in [(F(0),z),(z,F(16))]:
        for _ in range(50):
            s=(i+j)/2
            if (value(q,i)<0)==(value(q,s)<0):i=s
            else:j=s
        L.append(i);R.append(j)
    return list(zip(L,R))
def main():
    H=list(csv.DictReader((D/'rationnels.csv').read_text('utf8').splitlines()))
    V=[];B=[];C=[];rows=[]
    for (p,b),g in group(H,'position','omitted').items():
        if p!='both':continue
        d={t['metric']:tuple(F(t[k]) for k in ['intercept','linear','quadratic']) for t in g}
        assert all(9*x==a+c+k for x,a,c,k in zip(d['all'],d['guest'],d['mark'],d['controls']))
        a,h,c=d['controls']
        assert c>0 and 4*a*c>h*h
        L,R=bracket(d['guest']);U,W=bracket(d['mark'])
        low=max(L,U);high=min(R,W)
        assert low[1]<high[0]
        B.append(low[0]);C.append(high[1])
        for x in [F(3,2),F(2),(low[1]+high[0])/2]:
            m={k:value(q,x) for k,q in d.items()}
            # Convexity in w follows from the positive gain on the two controls.
            d1,E,Q=m['guest'],m['mark'],m['controls']
            assert value((E,d1-E-Q,Q),F(1,2))==m['mean']
            if low[1]<x<high[0]:assert max(d1,E)<0
            V.append(dict(omitted=b,gain=float(x),**{k:float(v) for k,v in m.items()},
                        reverse_all=int(max(d1,E)<0)))
        v=10**9
        def floor(x):return (x*v//1)/v
        def ceil(x):return -floor(-x)
        assert ceil(low[1])<floor(high[0])
        x=F(round(ceil(low[1])*v)+1,v);y=F(round(floor(high[0])*v)-1,v)
        assert x<y and all(value(d[t],z)<0 for z in (x,y) for t in ['guest','mark'])
        for t in ['guest','mark']:
            assert value(d[t],x)<0 and value(d[t],y)<0
        # Both endpoints of this narrower interval are strictly certified.
        record=dict(omitted=b,lo_lower=floor(low[0]),lo_upper=ceil(low[1]),hi_lower=floor(high[0]),hi_upper=ceil(high[1]),
                    safe_start=float(x),safe_end=float(y))
        rows.append(record)
    assert len(B)==7 and max(B[1:])>min(C[1:])
    write('intervalles',rows);write('cas',V)
    print(rows[0])
if __name__=='__main__':main()
