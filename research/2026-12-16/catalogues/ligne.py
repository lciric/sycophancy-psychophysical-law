"""C198. Certify the full radius of one arbitrary row replacement and up to two deletions at fixed p=7."""
from rigidite import *
import itertools as it
from collections import Counter

def variants(F,p,s):
    U,P,H=setup(F,p)
    n=len(F)
    diag=[r[k] for k,r in enumerate(P)]
    if not s:
        yield F,tuple(diag)
        for i,x in enumerate(F):
            q=[(int(i==k)-z)%MOD for k,z in enumerate(P[i])]
            for y in range(1<<p):
                if y in F:continue
                delta=[(j+1,((y>>j)&1)-((x>>j)&1)) for j in range(p) if ((x^y)>>j)&1]
                a=sum(H[j][k]*b*c for j,b in delta for k,c in delta)%MOD
                u=[sum(row[j]*b for j,b in delta)%MOD for row in U]
                b=(1+u[i])%MOD
                t=(b*b+a*q[i])%MOD
                G=F.copy();G[i]=y
                if not a*t:
                    yield G,direct(G,p)
                    continue
                g=pow(a,-1,MOD)
                l=g*pow(t,-1,MOD)%MOD
                yield G,tuple((d-g*r*r+l*((b*r+a*z)%MOD)**2)%MOD for d,r,z in zip(diag,u,q))
    else:
        for idx in it.combinations(range(n),s):
            keep=[k for k in range(n) if k not in idx]
            rows=[F[k] for k in keep]
            B=inverse([[(int(i==j)-P[i][j])%MOD for i in idx] for j in idx])
            if B is None:
                yield rows,None
                continue
            yield rows,tuple((diag[k]+sum(P[k][i]*P[k][j]*B[b][c] for b,i in enumerate(idx) for c,j in enumerate(idx)))%MOD for k in keep)
def profile(G,p):
    z=setup(G,p)
    if z is None:return None
    P=z[1]
    return tuple(sorted((P[i][i],tuple(sorted(r))) for i,r in enumerate(P)))
def inspect_list(F,p,s,details,meta,verify=False):
    K=1+len(F)*((1<<p)-len(F)) if not s else len(list(it.combinations(F,s)))
    seen={}
    stat=Counter()
    for j,(G,D) in enumerate(variants(F,p,s)):
        if verify or j in (1,77,K-1):assert direct(G,p)==D
        if D is None:
            stat['singular']+=1
            details.append(dict(**meta,kind='rank',x=' '.join(map(str,G)),y=''))
            continue
        if len(set(D))!=len(G):
            stat['tied']+=1
            if len(set(profile(G,p)))!=len(G):
                stat['rows']+=1
                details.append(dict(**meta,kind='tied_profiles',x=' '.join(map(str,G)),y=''))
        d=tuple(sorted(D))
        if d in seen:
            stat['ties_cross']+=1
            a=profile(G,p)
            for R in seen[d]:
                if a==profile(R,p):
                    stat['cross']+=1
                    details.append(dict(**meta,kind='same_profiles',x=' '.join(map(str,G)),y=' '.join(map(str,R))))
        seen.setdefault(d,[]).append(G)
    assert sum(map(len,seen.values()))+stat['singular']==K
    return dict(**meta,candidates=K,tied=stat['tied'],ties_cross=stat['ties_cross'],singular=stat['singular'],
               rows=stat['rows'],cross=stat['cross'],certified=int(not(stat['singular'] or stat['rows'] or stat['cross'])))
def run(out):
    F=[45,123,89,53,126,2,11,71,85,96,68]
    for s in (0,1,2):inspect_list(F,7,s,[],{},True)
    result=[];details=[]
    for row in csv.DictReader((ROOT/'listes.csv').open(encoding='utf8')):
        if row['kind']!='intact':continue
        L=list(map(int,row['catalogue'].split()))
        for s in (0,1,2):
            meta=dict(n=len(L),subset=row['subset'],edits=int(s==0),deletions=s)
            result.append(inspect_list(L,7,s,details,meta))
        if len(result)%24==0:print('verified',len(result)//3,'lists',flush=True)
    write(result,out/'ligne.csv')
    if not details:details=[dict(n=0,subset=0,edits=0,deletions=0,kind='none',x='',y='')]
    write(details,out/'ambigu.csv')
    print('certificates',sum(r['certified'] for r in result),'of',len(result))
if __name__=='__main__':
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            run(Path(td))
            for f in ('ligne.csv','ambigu.csv'):assert (Path(td)/f).read_bytes()==(ROOT/f).read_bytes()
    else:run(ROOT)
