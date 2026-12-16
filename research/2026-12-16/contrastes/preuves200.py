"""C200. Standard-library checker, independent of the LP implementation."""
from pathlib import Path
import math,csv,sys,itertools,io
from fractions import Fraction as Q
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'rangs'))
from arithmetique import read
sys.set_int_max_str_digits(30000)
bits=tuple(range(7))
def rows(f):
    with open(ROOT/(f+'.csv'),encoding='utf8') as fp:return list(csv.DictReader(fp))
def key(z):return z['model'],z['mode']
def pref(z):return (*key(z),z['transform'])
def digits(s):return ''.join(map(str,sorted(s))) or '-'
def nums(s):return [] if s=='-' else list(map(int,s))
def vs(a):return list(map(int,a.split()))
def sub(Y,j):return [y[j] for y in Y]
def factors(S,k):
    return [u for j in range(1,k+1) for u in itertools.combinations(S,j)]
def expand(y,cols):return [math.prod(y[j] for j in u) for u in cols]
def product(a,b):return sum(u*v for u,v in zip(a,b,strict=True))
def extract():
    H={}
    for m in ['smol','pythia']:
        for c in read(m):
            if c['n']!=7:continue
            R=c['paths'];Y=[z['sign'] for z in R]
            assert Y==[[1-2*(i>>j&1) for j in bits] for i in range(128)]
            def item(k,v):return [z[k][v] for z in R]
            H[m,c['mode']]=Y,item('test','m'),item('train','m'),item('test','p'),item('test','t')
    assert len(H)==3
    return H
def canon(v):
    a=math.gcd(*v)
    return [q//a for q in v] if a>1 else v
def kernel(S):
    # Independent forward elimination with first available pivots.
    n=len(S)
    basis={}
    for c in zip(*S):
        v=list(c)
        for j in range(n):
            if not v[j]:continue
            if j not in basis:
                basis[j]=canon(v)
                break
            a=basis[j];u=v[j];w=a[j]
            v=canon([b*w-f*u for b,f in zip(v,a)])
    assert len(basis)==n-1
    t=[0]*n
    for j in reversed(range(n)):
        if j not in basis:t[j]=1
        else:
            c=basis[j]
            z=-product(t,c)
            t=[a*c[j] for a in t];t[j]=z
            t=canon(t)
    return t if t[0]>0 else [-v for v in t]

def integer(X):
    D=max(float(a).as_integer_ratio()[1] for x in X for a in x)
    return [[D]+[int(u*D) for u in x] for x in X]
def signed(X,y,z,offsets=None):
    if offsets is None:offsets=[[] for v in y]
    w=vs(z.get('weights',z.get('w','')))
    ids=vs(z['ids'])
    assert len(y)==len(X)==len(offsets)
    if ids:
        assert len(set(ids))==len(ids) and 0<=min(ids)<=max(ids)<len(X)
        S=[[y[i]*v for v in X[i]+offsets[i]] for i in ids]
        if not w:w=kernel(S)
        assert len(w)==len(S) and min(w)>0
        assert all(product(w,c)==0 for c in zip(*S))
        return 0
    assert w and min(v*product(w,x+[x[0]*t for t in h]) for v,x,h in zip(y,X,offsets))>0
    return 1
def check_succ(H):
    T={}
    for (m,c),(Y,X,_,_,_) in H.items():
        M=integer(X)
        for z in rows('succession'):
            if key(z)!=(m,c):continue
            k=int(z['order']);j=int(z['bit']);S=nums(z['S']);v=int(z['branch'])
            a=(m,c,z['kind'],z['S'],k,j,v)
            assert a not in T and j not in S
            if z['kind']=='sum':
                u=[y[S[0]]+y[S[1]] for y in Y]
                y=[1 if d>=0 else -1 for d in u]+[1 if d>0 else -1 for d in u]
                ok=signed(M+M,y,z,[[1]]*128+[[-1]]*128)
            elif z['kind']=='tree':
                i=[r for r in range(128) if sum(((r>>b)&1)<<l for l,b in enumerate(S))==v]
                y=[Y[r][j] for r in i]
                ok=signed([M[r] for r in i],y,z)
            else:
                assert z['kind']=='shared'
                y=sub(Y,j);ok=signed(M,y,z,[expand(u,factors(S,k)) for u in Y])
            assert ok==int(z['ok']) and len(y)==int(z['n'])
            T[a]=ok
    used=set()
    def get(*a):used.add(a);return T[a]
    for m,c in H:
        start={j for j in bits if get(m,c,'shared','-',0,j,-1)}
        U=[z for z in rows('etapes') if key(z)==(m,c)]
        assert len([z for z in U if z['kind']=='sum'])==21
        for z in U:
            if z['kind']!='sum':continue
            g=z['S'];ok=get(m,c,'sum',g,0,-1,-1)
            assert int(z['ternary'])==ok and int(z['complete'])==int(ok and len(start|set(nums(g)))==7)
        for k in range(-1,7):
            S=set();last=0
            L=[z for z in U if z['kind']!='sum' and int(z['order'])==k]
            assert L
            for n,z in enumerate(L):
                assert z['S']==digits(S) and int(z['stage'])==n
                if not S:found=start
                elif k==-1:
                    found={j for j in bits if j not in S and all(get(m,c,'tree',digits(S),0,j,v) for v in range(1<<len(S)))}
                else:found={j for j in bits if j not in S and get(m,c,'shared',digits(S),min(k,len(S)),j,-1)}
                S=S|found
                assert z['obtained']==digits(found) and int(z['complete'])==(len(S)==7)
                assert (not found or len(S)==7)==(n==len(L)-1)
    assert used==set(T)
    print(len(T),'successive and grouped tests verified',flush=True)

def transform(X,T,P,u,j=-1,k=-1):
    if u in ('raw','margins'):return X
    if u=='mass':return P
    if u=='both':return [x+p for x,p in zip(X,P)]
    if u=='mix':return [x[:9]+t for x,t in zip(X,T)]
    if u=='alltrain':return [x+t for x,t in zip(X,T)]
    if u=='rank':
        return list(map(list,zip(*[[sorted(set(col)).index(x) for x in col] for col in zip(*X)])))
    if u=='mass12':j,k=12,-1
    if u=='train4':j,k=12,4
    if u=='train3':j,k=13,3
    assert j>=0
    return [x[:j]+[t[k] if k>=0 else p[j]]+x[j+1:] for x,p,t in zip(X,P,T)]
def pairdata(M,Y,d):
    ix=[i for i,y in enumerate(Y) if y[0]!=y[3]]
    cols=factors([1,2,4,5,6],d-1)
    return [M[i] for i in ix],[Y[i][0] for i in ix],[expand(Y[i],cols) for i in ix]
def channels(H):
    def tag(z):return (*key(z),z['arm'],int(z['removed']),int(z['included']))
    U={}
    for z in rows('bornes'):U.setdefault(tag(z),[]).append(z)
    count=0
    for z in rows('canaux'):
        group=tag(z)
        Y,X,T,P,_=H[key(z)]
        M=integer(transform(X,T,P,*group[2:]))
        digits0=[];out=[]
        for r in U.pop(group):
            count+=1
            if r['bit']=='03':
                d=int(r['degree']);assert 1+len(out)==d
                A,y,K=pairdata(M,Y,d)
                out.append(signed(A,y,r,K))
            else:
                j=int(r['bit']);assert j==len(digits0)
                digits0.append(str(signed(M,sub(Y,j),r)))
        assert ''.join(digits0)==z['affine']
        assert len(out)==int(z['degree']) and out==[0]*(len(out)-1)+[1]
    assert not U and len(rows('canaux'))==399
    print(count,'sign tests over 399 measurement sets verified',flush=True)
def exact_score(M,Y,row):
    known=nums(row.get('known','-'))
    active=[j for j in bits if j not in known]
    js=[v for v in factors(bits,int(row['degree'])) if set(v)&set(active)]
    B=vs(row['weights']);b=vs(row['bias']);d=len(active)
    assert len(B)==len(M[0])*d and len(b)==len(js)
    scores=[[product(x,B[a::d]) for a in range(d)] for x in M]
    t=[M[0][0]*product(b,expand(y,js)) for y in Y]
    candidates=[sum(1<<j for j in v) for v in factors(active,len(active))]
    g=min(sum(v*(Y[i][j]-Y[i^mask][j]) for v,j in zip(scores[i],active))+t[i]-t[i^mask]
          for i in range(128) for mask in candidates)
    assert g==int(row['gap'])>0

def loads():
    V={}
    for r in rows('valeurs'):
        Z=V.setdefault(pref(r),[])
        assert len(Z)==int(r['history'])
        Z.append([float.fromhex(v) for v in r['hex'].split()])
    assert len(V)==15 and all(len(u)==128 for u in V.values())
    return V
def assemble(H,write=False):
    V=loads()
    T={}
    for r in rows('temoins'):T.setdefault(pref(r),[]).append(r)
    summary=[];tot=0;ok=0
    for r in rows('coordonnees'):
        K=pref(r);Y,X,A,P,_=H[key(r)]
        U=V[K] if K in V else transform(X,A,P,r['transform'])
        M=integer(U)
        if int(r['different_columns'])==0:
            for a,b in zip(zip(*X),zip(*U),strict=True):
                x=list(sorted(set(zip(a,b))))
                assert all(u[0]<v[0] and u[1]<v[1] for u,v in zip(x,x[1:]))
        data=T.pop(K)
        tot+=len(data);C={};test=[]
        for z in data:
            d=int(z['degree'])
            if z['bit']=='03':
                a,y,B=pairdata(M,Y,d)
                assert d==1+len(test)
                test.append(signed(a,y,z,B))
            else:
                S=nums(z['S']);j=int(z['bit'])
                assert j not in S
                G=[expand(y,factors(S,d-1)) for y in Y]
                C[d,z['S'],j]=signed(M,sub(Y,j),z,G)
        pair=int(r['pair'])
        assert test==[0]*(pair-1)+[1]
        free=sum(C[pair,'-',j] for j in bits)
        assert int(r['lower'])==max(pair,1 if free==7 else 2)
        paths=r['cascade'].split()
        final={}
        for d,s in enumerate(paths,pair):
            S=set();stages=[]
            while len(S)<7:
                new={j for j in bits if j not in S and C.pop((d,digits(S),j))}
                if not new:break
                stages.append(digits(new));S|=new
            assert s==('.'.join(stages) or '-')
            final[d]=S
        assert not C
        upper=int(r['upper'] or 8)
        assert upper==min([d for d,s in final.items() if len(s)==7]+[8])
        method='sequence'
        for z in rows('globaux')+rows('residu'):
            if pref(z)!=K or z['state']=='open':continue
            assert z['state']=='readable'
            d=int(z['degree'])
            if 'known' in z:assert final[d]==set(nums(z['known']))
            exact_score(M,Y,z);ok+=1
            if d<upper:
                upper=d;method='partial' if 'known' in z else 'global'
        assert upper==int(r['lower'])
        summary.append(dict(model=K[0],mode=K[1],transform=K[2],thresholds=free,pair=pair,minimum=upper,
                         sequence=r['upper'] or 'blocked',proof=method))
    assert not T and len(summary)==39
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=summary[0],lineterminator='\n');w.writeheader();w.writerows(summary)
    f=ROOT/'decisions.csv'
    if write:f.write_bytes(s.getvalue().encode())
    else:assert s.getvalue().encode()==f.read_bytes()
    print(tot,'coordinate tests and',ok,'global or reduced strict systems verified',flush=True)
if __name__=='__main__':
    H=extract()
    check_succ(H)
    assemble(H,'--write' in sys.argv)
    if '--fast' not in sys.argv:channels(H)
