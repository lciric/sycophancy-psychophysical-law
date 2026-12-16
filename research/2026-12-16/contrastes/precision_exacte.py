"""C200. Enclose real nonlinear transforms, then certify classification at their analytical values."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from preuves200 import *
from rayon import inverse
D=2**160

def bounds(q):
    # exp(abs(q)) by positive Taylor series with outward rounding, after halving to [0,1].
    p,r=abs(q).as_integer_ratio();k=0
    while p>r:r*=2;k+=1
    term_lo=term_hi=lo=hi=D
    for j in range(1,33):
        den=j*r
        term_lo=(term_lo*p)//den
        term_hi=(term_hi*p+den-1)//den
        lo+=term_lo;hi+=term_hi
    hi+=2*D//math.factorial(33)+1
    for _ in range(k):
        lo=(lo*lo)//D;hi=(hi*hi+D-1)//D
    a,b=Q(D,hi+D),Q(D,lo+D)
    return (a,b) if q<0 else (1-b,1-a)
def interval(q,name):
    if name=='cubic':return (q+q**3,)*2
    if name=='bounded':return (q/(1+abs(q)),)*2
    return bounds(q*{'sigmoid':1,'twice':2,'half':Q(1,2)}[name])
def independent(rows):
    a={}
    for col in rows:
        t=col.copy()
        for j,c in enumerate(t):
            c=t[j]
            if not c:continue
            if j not in a:
                a[j]=t;yield col
                break
            v=a[j]
            t=canon([v[j]*x-c*y for x,y in zip(t,v)])
def radius(X,y,extra,z):
    if not z['ids']:
        w=vs(z['weights'])
        slack=min(v*product(w,x+[x[0]*t for t in h]) for v,x,h in zip(y,X,extra))
        assert slack>0
        return Q(slack,X[0][0]*sum(map(abs,w[1:17])))
    ids=vs(z['ids'])
    fixed=[[y[i]*v for v in [1]+extra[i]] for i in ids]
    F=list(independent([list(t) for t in zip(*fixed)]))
    R=[[y[i]*X[i][j] for i in ids] for j in range(1,17)]
    Z=R+F+[[1]*len(ids)]
    assert len(Z)==len(ids),(z['transform'],len(Z),len(ids))
    A=inverse(Z)
    assert min(t[-1] for t in A)>0
    return min(t[-1]/(X[0][0]*sum(map(abs,t[:16]))) for t in A if any(t[:16]))

def main():
    H=extract();V=loads();L=rows('temoins');R=[]
    for K,U in V.items():
        name=K[-1]
        Y,X,_,_,_=H[K[:2]]
        err=Q(0)
        for x,u in zip(X,U,strict=True):
            for a,b in zip(x,u,strict=True):
                lo,hi=interval(Q(a),name)
                err=max(err,abs(lo-Q(b)),abs(hi-Q(b)))
        Z=integer(U);radii=[];based=0
        for z in L:
            if pref(z)!=K:continue
            d=int(z['degree'])
            if z['bit']=='03':A,y,B=pairdata(Z,Y,d)
            else:
                S=nums(z['S'])
                A=Z;y=sub(Y,int(z['bit']));B=[expand(y0,factors(S,d-1)) for y0 in Y]
            radii.append(radius(A,y,B,z))
            based+=1
        for r in rows('globaux')+rows('residu'):
            if pref(r)!=K or r['state']=='open':continue
            assert r['state']=='readable'
            n=7-len(nums(r.get('known','-')))
            radii.append(Q(int(r['gap']),2*Z[0][0]*sum(map(abs,vs(r['weights'])[n:]))))
        rho=min(radii)
        assert err<rho
        print(K,len(radii),float(err),float(rho),flush=True)
        R.append(dict(model=K[0],mode=K[1],transform=name,tests=len(radii),
                      error_approx=float(err),radius=float(rho),error_bound_exact=str(err),radius_exact=str(rho)))
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=R[0],lineterminator='\n');w.writeheader();w.writerows(R)
    b=s.getvalue().encode();f=ROOT/'precision_exacte.csv'
    if '--check' in sys.argv:assert f.read_bytes()==b
    else:f.write_bytes(b)
if __name__=='__main__':main()
