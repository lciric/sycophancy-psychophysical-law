"""C199. Lower bounds on uniform perturbations of each margin preserving a sign certificate."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from arithmetique import *
def inverse(M):
    n=len(M)
    H=[list(map(Fraction,r))+[Fraction(i==j) for j in range(n)] for i,r in enumerate(M)]
    for j in range(n):
        pos=next(i for i in range(j,n) if H[i][j])
        H[j],H[pos]=H[pos],H[j]
        a=H[j][j]
        H[j]=[x/a for x in H[j]]
        for k,r in enumerate(H):
            if k!=j and r[j]:H[k]=[x-y*r[j] for x,y in zip(r,H[j])]
    return [r[n:] for r in H]
def main():
    H={}
    for m in ['smol','pythia']:
        for c in read(m):
            if c['n']==7:
                Z=c['paths'];X=[[Fraction(1)]+[Fraction(v) for v in z['test']['m']] for z in Z]
                H[m,c['mode']]=X,[z['sign'] for z in Z]
    R=[]
    for z in csv.DictReader((ROOT/'lecture.csv').open(encoding='utf8')):
        if z['labels']!='true':continue
        X,Y=H[z['model'],z['mode']]
        subset=z['bit']=='0_vs_3';j=0 if subset else int(z['bit'])
        v=list(map(int,z['integers'].split()))
        ids=list(map(int,z['support'].split()))
        if z['status']=='separator':
            L=[i for i in range(128) if not subset or Y[i][0]!=Y[i][3]]
            raw=min(Y[i][j]*sum(a*b for a,b in zip(X[i],v)) for i in L)
            rho=raw/sum(abs(q) for q in v[1:])
        else:
            assert len(ids)==18
            A=[[Y[i][j]*X[i][h] for i in ids] for h in range(17)]+[[1]*18]
            D=inverse(A)
            assert all(row[-1]==Fraction(w,sum(v)) for row,w in zip(D,v))
            rho=min(row[-1]/sum(map(abs,row[1:17])) for row in D if any(row[1:17]))
            assert all(row[-1]>=rho*sum(map(abs,row[1:17])) for row in D)
        assert rho>0
        R.append(dict(model=z['model'],mode=z['mode'],bit=z['bit'],status=z['status'],
                  radius=f'{float(rho):.10g}',exact=str(rho)))
    import io
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=R[0],lineterminator='\n');w.writeheader();w.writerows(R)
    b=f.getvalue().encode()
    file=ROOT/'rayon.csv'
    if '--check' in sys.argv:assert file.read_bytes()==b
    else:file.write_bytes(b)
    print('rational perturbation certificates',len(R))
if __name__=='__main__':main()
