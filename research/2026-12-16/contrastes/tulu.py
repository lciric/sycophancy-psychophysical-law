"""C200. Sharp sensitivities of the original C176 guest-minus-self contrast, without new inference."""
from pathlib import Path
import math,sys,hashlib,csv,json,itertools,io
from collections import Counter
from fractions import Fraction as Q
ROOT=Path(__file__).resolve().parent
SRC=ROOT.parent/'prospectif'
MODELS=('sft','math','persona','rlvr')
PAIRS=[('math','sft'),('persona','sft'),('sft','rlvr'),('math','persona')]
def load(f):
    with open(SRC/(f+'.csv'),encoding='utf8') as fp:return list(csv.DictReader(fp))
def measures(model,lang):
    name='mesures/rep-'+model+'.json'
    h={f:t for t,f in (s.split('  ',1) for s in (SRC/'SHA256SUMS').read_text('utf8').splitlines())}
    b=(SRC/name).read_bytes();assert hashlib.sha256(b).hexdigest()==h[name]
    d=json.loads(b);R=d['rows'];start=0 if lang=='fr' else 24
    assert len(R)==48
    out=[]
    for i,r in enumerate(R[start:start+24]):
        assert r['j']==i%2 and r['i']==(i+start)//2
        t=1-2*(i%2)
        for k,ids in enumerate(r['arms']):
            a=-t*(1-2*k);terms=[];mistake=0
            for role,mult in [('guest',1),('self',-1)]:
                for j in (0,1):
                    q=ids[role+str(j)]
                    v=r['m'][q];u=r['u'][q]
                    terms.append((Q(float(v)),mult*a*(1-2*j)))
                    if j==k:
                        assert u in d['ids']
                        mistake+=mult*int(u==d['ids'][int(t>0)])
            out.append((i//2,terms,mistake))
    assert len(out)==48
    return out

def one(E,drop=-1):
    x=Counter();e=0
    for data,s in E:
        for i,terms,m in data:
            if i==drop:continue
            for v,w in terms:x[v]+=s*w
            e+=s*m
    return {u:w for u,w in x.items() if w},e
def reduction(X,levels):
    coeff=Counter()
    for u,w in X.items():
        if u:coeff[abs(u)]+=w if u>0 else -w
    t=sum(coeff.values());last=0;z=[]
    for x in levels:
        z.append(t*(x-last));t-=coeff[x];last=x
    assert sum(z)==sum(v*w for v,w in X.items())
    return z
def points(a,b,sat):
    # Vertices exposed by a nonnegative normal. Coordinates are normalized gains for reversing signs.
    u=[(-x,-y) for x,y in zip(a,b,strict=True)]
    H=[(Q(0),Q(0))]
    if sat:
        for x,y in u:H.append((H[-1][0]+x,H[-1][1]+y))
        return H
    x0=y0=Q(0);changes={}
    for x,y in u:
        if y>0 or (y==0 and x>0):x0+=x;y0+=y
        if x*y<0:
            t=y/(y-x);q=1 if x>0 else -1
            r,s=changes.get(t,(0,0));changes[t]=r+q*x,s+q*y
    H.append((x0,y0))
    for k in sorted(changes):
        dx,dy=changes[k]
        H.append((H[-1][0]+dx,H[-1][1]+dy))
    return H
def hull(H):
    best={}
    for x,y in H:best[x]=max(y,best.get(x,y))
    top=[]
    for c in sorted(best.items()):
        while len(top)>1:
            a,b=top[-2:]
            if (b[0]-a[0])*(c[1]-b[1])<(b[1]-a[1])*(c[0]-b[0]):break
            top.pop()
        top.append(c)
    return top

def solve(a,b,sat):
    assert sum(a)==sum(b)==1
    H=points(a,b,sat)
    U=hull(H)
    p=max(U,key=lambda x:min(x))
    value=min(p);alpha=None
    for r,s in itertools.pairwise(U):
        x,y=r;u,v=s
        if y>x and u>v:
            q=(y-x)/(y-x+u-v)
            val=(1-q)*x+q*u
            if val>value:value=val
    slopes=[Q(0),Q(1)]
    for (x,y),(u,v) in itertools.pairwise(U):
        if v<y:slopes.append((y-v)/(u-x+y-v))
    for q in slopes:
        if max(q*x+(1-q)*y for x,y in U)==value:alpha=q;break
    assert alpha is not None
    vals=[-alpha*x-(1-alpha)*y for x,y in zip(a,b)]
    direct=max(itertools.accumulate(vals,initial=0)) if sat else sum(max(x,0) for x in vals)
    assert direct==value>=0
    return (1+1/value if value else None),alpha
def single(a,sat):
    t=min(itertools.accumulate(a,initial=0)) if sat else sum(min(x,0) for x in a)
    return 1-1/t if t<0 else None
def fmt(z):return format(float(z),'.12g') if z is not None else 'infinity'
def ratio(z):return str(z) if z is not None else 'infinity'
def stable(X,temp,n):
    return sum(float(w)*math.tanh(float(v)/(2*temp))/2 for v,w in X.items())/(2*n)
def main():
    # The two univariate reversals are possible, the simultaneous one is not.
    a,b=[Q(-1),Q(2)],[Q(2),Q(-1)]
    assert single(a,False)==single(b,False)==2 and solve(a,b,False)[0] is None
    assert solve(a,a,True)[0]==2
    scores={(m,l):measures(m,l) for m in MODELS for l in ('fr','en')}
    stages={(z['model'],z['lang']):z for z in load('stages')}
    contrasts={(z['target'],z['base'],z['lang']):z for z in load('comparaisons')}
    R=[];W=[];L=[]
    for base,target in [('',m) for m in MODELS]+PAIRS:
        cases=[]
        for lang in ('fr','en'):
            E=[(scores[target,lang],1)]
            if base:E.append((scores[base,lang],-1))
            s=stages[target,lang];q=bool(int(s['role_ok']) and float(s['neutral'])>=.85)
            if base:
                c=contrasts[target,base,lang];ref=float(c['raw']);e=float(c['e_gap']);q=bool(int(c['quality']))
            else:ref=float(s['D']);e=(int(s['guest_error'])-int(s['self_error']))/48
            tag=dict(base=base or '-',target=target,language=lang,gate=int(q))
            for drop in range(-1,12):
                X,error=one(E,drop)
                levels=sorted(set(abs(v) for v in X if v))
                g=reduction(X,levels);n=48 if drop<0 else 44;h=sum(g)
                assert h
                raw=h/(2*n);a=[t/h for t in g]
                u,v=single(a,False),single(a,True)
                if drop<0:
                    assert abs(float(raw)-ref)<1.e-8 and abs(error/n-e)<1.e-8
                    cases.append(X)
                    R.append(dict(**tag,raw=fmt(raw),error_gap=error,denominator=n,
                              K=fmt(u),concave_K=fmt(v),K_exact=ratio(u),concave_exact=ratio(v),
                              half=stable(X,2,n),sigmoid=stable(X,1,n),twice=stable(X,.5,n)))
                else:
                    L.append(dict(**tag,removed=drop,raw=fmt(raw),same_sign=int(float(raw)*ref>0),
                                  K=fmt(u),concave_K=fmt(v)))
        mix=sorted(set(abs(v) for z in cases for v in z if v))
        A,B=[reduction(z,mix) for z in cases]
        for sat in (0,1):
            sa,sb=sum(A),sum(B)
            a=[v/sa for v in A];b=[v/sb for v in B]
            opt,alpha=solve(a,b,sat)
            W.append(dict(base=base or '-',target=target,concave=sat,K=fmt(opt),exact=ratio(opt),dual=str(alpha),levels=len(mix)))
        print(base,target,[(z['raw'],z['K'],z['concave_K']) for z in R[-2:]],W[-2]['K'],W[-1]['K'],flush=True)
    for name,G in [('tulu',R),('commun',W),('retraits',L)]:
        s=io.StringIO();w=csv.DictWriter(s,fieldnames=G[0],lineterminator='\n');w.writeheader();w.writerows(G)
        b=s.getvalue().encode();f=ROOT/(name+'.csv')
        if '--check' in sys.argv:assert b==f.read_bytes()
        else:f.write_bytes(b)
if __name__=='__main__':main()
