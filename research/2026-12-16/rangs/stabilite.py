"""C199. Sufficient exact entrywise radii preserving minimum order in the specified score class."""
from pathlib import Path
import sys,math,itertools,io
sys.path.insert(0,str(Path(__file__).resolve().parent))
from preuves import rows,read,Fraction,csv,ROOT
from rayon import inverse

def monomials(y,deg):
    return [math.prod(c) for k in range(1,deg+1) for c in itertools.combinations(y,k)]

def negative(X,Y,m,mode,degree):
    row=next(z for z in rows('paire') if z['model']==m and z['mode']==mode and z['a']=='0' and z['b']=='3' and int(z['degree'])==degree-1)
    assert row['state']=='collision'
    ix=list(map(int,row['support'].split()))
    w=list(map(int,row['weights'].split()))
    M=[X[i]+monomials([Y[i][k] for k in (1,2,4,5,6)],degree-2) for i in ix]
    assert len(M)==len(M[0])+1
    A=[[Y[i][0]*v[k] for i,v in zip(ix,M)] for k in range(len(M[0]))]+[[1]*len(ix)]
    D=inverse(A)
    assert all(r[-1]==Fraction(u,sum(w))>0 for r,u in zip(D,w))
    return min(r[-1]/sum(map(abs,r[1:17])) for r in D if any(r[1:17]))

def positive(X,Y,degree,f):
    row=rows(f)[0]
    assert int(row['degree'])==degree and row['state']=='readable'
    d=max(q.denominator for x in X for q in x)
    w=list(map(int,row['weights'].split()))
    b=list(map(int,row['bias'].split()))
    T=[d*sum(u*v for u,v in zip(b,monomials(y,degree),strict=True)) for y in Y]
    S=[[sum(v*int(u*d) for v,u in zip(w[k::7],x)) for k in range(7)] for x in X]
    R=[];cache={}
    for i,a in enumerate(Y):
        for j,c in enumerate(Y):
            if i==j:continue
            u=tuple(v-z for v,z in zip(a,c))
            if u not in cache:
                cache[u]=d*sum(abs(sum(v*z for v,z in zip(w[k:k+7],u))) for k in range(7,len(w),7))
            gap=sum(v*z for v,z in zip(S[i],u))+T[i]-T[j]
            assert gap>=int(row['gap'])>0
            if cache[u]:R.append(Fraction(gap,cache[u]))
    return min(R)

def main():
    result=[]
    for m in ['smol','pythia']:
        for c in read(m):
            if c['n']!=7:continue
            mode=c['mode']
            X=[[Fraction(1)]+[Fraction(v) for v in z['test']['m']] for z in c['paths']]
            Y=[z['sign'] for z in c['paths']]
            degree=4 if m=='pythia' else 2 if mode=='adam' else 1
            if degree==1:
                yes=min(Fraction(z['exact']) for z in rows('rayon') if z['model']==m and z['mode']==mode and z['bit'].isdigit())
                no=None
            else:
                yes=positive(X,Y,degree,'fermer' if degree==2 else 'pythia')
                no=negative(X,Y,m,mode,degree)
            rho=min(yes,no) if no else yes
            assert rho>0
            result.append(dict(model=m,mode=mode,degree=degree,radius='%.12g'%float(rho),upper_order_exact=yes,
                               lower_order_exact=no or '',radius_exact=rho))
            print(m,mode,degree,float(rho),float(yes),no and float(no),flush=True)
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=result[0],lineterminator='\n');w.writeheader();w.writerows(result)
    f=ROOT/'stabilite.csv';b=s.getvalue().encode()
    if '--check' in sys.argv:assert f.read_bytes()==b
    else:f.write_bytes(b)
if __name__=='__main__':main()
