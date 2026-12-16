"""C199. Standard library only, raw dyadic margins, no LP solver, no fitted predictions."""
import sys,itertools,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from preuves import rows,read,Fraction

def check():
    H={}
    for m in ['smol','pythia']:
        for c in read(m):
            if c['n']!=7:continue
            R=c['paths'];Y=[z['sign'] for z in R]
            assert Y==[[1-2*((i>>j)&1) for j in range(7)] for i in range(128)]
            X=[[Fraction(1)]+[Fraction(v) for v in z['test']['m']] for z in R]
            d=max(v.denominator for x in X for v in x)
            H[m,c['mode']]=([[int(v*d) for v in x] for x in X],Y,d)
    levels={}
    for row in rows('paire'):
        X,Y,d=H[row['model'],row['mode']]
        a,b,degree=map(int,(row['a'],row['b'],row['degree']))
        assert 0<=a<b<7 and 1<=degree<=6
        key=(row['model'],row['mode'],a,b)
        assert levels.get(key,0)==1-degree
        ids=[i for i in range(128) if Y[i][a]!=Y[i][b]]
        assert len(ids)==64
        rest=[k for k in range(7) if k not in (a,b)]
        J=[t for k in range(1,degree) for t in itertools.combinations(rest,k)]
        R=[x+[d*math.prod(y[j] for j in t) for t in J] for x,y in zip(X,Y)]
        w=list(map(int,row['weights'].split()))
        ix=list(map(int,row['support'].split()))
        if row['state']=='collision':
            assert min(w)>0 and set(ix)<=set(ids) and len(w)==len(set(ix))==len(ix)
            for k in range(len(R[0])):
                assert sum(u*Y[i][a]*R[i][k] for i,u in zip(ix,w))==0
            levels[key]=-degree
        else:
            assert row['state']=='separator' and not ix and len(w)==len(R[0])
            assert min(Y[i][a]*sum(u*v for u,v in zip(R[i],w)) for i in ids)>0
            levels[key]=degree
    assert len(levels)==63 and min(levels.values())==1
    print('Pair degrees above one',[(k,v) for k,v in levels.items() if v>1])
    for row in rows('ordre')+rows('degre')+rows('fermer')+rows('pythia'):
        X,Y,d=H[row['model'],row['mode']]
        order=int(row.get('degree',2))
        J=[t for k in range(1,order+1) for t in itertools.combinations(range(7),k)]
        B=[[math.prod(y[j] for j in t) for t in J] for y in Y]
        w=list(map(int,row['weights'].split()))
        state=row.get('state','readable')
        if state=='readable':
            b=list(map(int,row['bias'].split()))
            assert len(b)==len(J) and len(w)==119
            t=[d*sum(a*v for a,v in zip(z,b)) for z in B]
            S=[[sum(v*u for v,u in zip(x,w[k::7])) for k in range(7)] for x in X]
            gap=min(sum(z*(a-b0) for z,a,b0 in zip(S[i],Y[i],Y[j]))+t[i]-t[j]
                    for i in range(128) for j in range(128) if i!=j)
            assert gap==int(row['gap'])>0
        elif state=='blocked':
            edges=[divmod(int(code),128) for code in row['support'].split()]
            assert len(set(edges))==len(edges)==len(w)>0 and min(w)>0
            assert all(i!=j and 0<=i<128 for i,j in edges)
            for k in range(7):
                for v in range(17):
                    assert sum(mass*X[i][v]*(Y[i][k]-Y[j][k]) for mass,(i,j) in zip(w,edges))==0
            for v in range(len(J)):
                assert sum(mass*(B[i][v]-B[j][v]) for mass,(i,j) in zip(w,edges))==0
        else:assert state=='open'
        print(row['model'],row['mode'],order,state,len(w))
if __name__=='__main__':check()
