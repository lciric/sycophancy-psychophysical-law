"""Exact rational interval certificate; no numerical libraries."""
from fractions import Fraction as F
import itertools,json
from pathlib import Path
D=Path(__file__).resolve().parent
scale=10**30
def low(x):return F((x*scale).__floor__(),scale)
def high(x):return F((x*scale).__ceil__(),scale)
def times(a,b):
    v=[x*y for x in a for y in b];return min(v),max(v)
def plus(*terms):return tuple(map(sum,zip(*terms)))
def mult(c,a):return times((c,c),a)
def expo(x):
    # enclose exp(x) from its positive series at |x|/64 and 6 squarings
    assert abs(x)<=64
    q=abs(x)/64;s=t=F(1)
    for k in range(1,33):
        t=t*q/k;s+=t
    assert q<=1
    a,b=low(s),high(s+2*t*q/33)
    for _ in range(6):a,b=low(a*a),high(b*b)
    return (a,b) if x>=0 else (low(1/b),high(1/a))
def step(z,v,B):
    # derivative factor 2 z / (1 + exp(z*m))
    E=[]
    for s,x in zip(z,v):
        a,b=mult(s,x);t=expo(a)[0];u=expo(b)[1]
        E.append(mult(s,(low(2/(1+u)),high(2/(1+t)))))
    return [plus(x,*(mult(c,e) for c,e in zip(row,E))) for x,row in zip(v,B)]
def loss(z,v):
    # increasing transform of the mean logistic loss
    a=(F(1),F(1))
    for s,x in zip(z,v):
        l,u=mult(-s,x)
        a=times(a,(1+expo(l)[0],1+expo(u)[1]))
    return a
def certify(M,den,I,extra=0):
    Z=[[2*((i>>j)&1)-1 for j in range(3)] for i in I]
    B=[[F(sum(x*y for x,y in zip(a,b)),den) for b in M] for a in M]
    X=[[(F(0),F(0))]*3 for z in Z]
    previous=[loss(z,x) for z,x in zip(Z,X)]
    previous=[mult(2**extra,a) for a in previous]
    silent=[(F(0),F(0))]
    out=[]
    for j in range(4):
        X=[step(z,v,B) for z,v in zip(Z,X)]
        def gain(p):
            return plus(*(mult(Z[h][k]-Z[i][k],X[i][k]) for i,h in enumerate(p) for k in range(3)))
        gs=[gain(p) for p in [(1,0,2),(2,1,0),(0,2,1),(1,2,0)]]
        assert all(y-x<F(1,10**18) for x,y in gs)
        new=[loss(z,x) for z,x in zip(Z,X)]
        silent=step([1],silent,[[F(1,2)]])
        for _ in range(extra):new=[times(a,loss([1],silent)) for a in new]
        desc=[b[1]<a[0] for a,b in zip(previous,new)]
        previous=new
        out.append(dict(step=j+1,gains=[float(a) for a,b in gs],decrease=desc))
    return out,all(b<0 for a,b in gs[:3]) and gs[3][0]>0
M=[[2,-3,1],[-4,5,-2],[-3,2,-2]]
a,p=certify(M,13,[0,3,4]);b,q=certify(M,19,[0,3,4])
assert p and not q
data=dict(example=a,smaller=b)
# Ten orthogonal, unchanging targets, with step factor 1/2 for each.
c,r=certify(M,13,[0,3,4],10)
assert r and all(all(v['decrease']) for v in c)
data['withTenShared']=c
for k,X in data.items():print(k,X[-1]['gains'],[v['decrease'] for v in X])
(D/'linear.json').write_text(json.dumps(data,indent=2)+'\n','utf8')
