"""C206. Exact non-strict witness at the lower bound. Mix with an existing strict solution."""
from etalonnage import *
def construct(F,d,lo):
    from scipy.optimize import linprog
    import warnings
    A=F//d[None,:]
    assert np.array_equal(A*d,F)
    a=d*lo.denominator;b=d*lo.numerator
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='Unrecognized options detected')
        out=linprog(np.zeros(len(d)),A_ub=-A,b_ub=np.zeros(len(A)),bounds=list(zip(a,b)),method='highs-ds',options={'threads':1})
    assert out.success,out.message
    z=out.x
    I=np.where((z-a>.0001)&(b-z>.0001))[0]
    x=[int(u) for u in np.where(z-a<b-z,a,b)]
    for j in I:x[j]=0
    # Active inequalities determine the remaining increments of a basic solution.
    order=np.argsort(np.abs(A@z))
    base={}
    for i in order:
        if len(base)==len(I):break
        row=[Q(int(r)) for r in A[i,I]]+[Q(-sum(int(u)*v for u,v in zip(A[i],x)))]
        for j,r in base.items():
            if row[j]:row=[v-row[j]*u for v,u in zip(row,r)]
        if not any(row[:-1]):continue
        k=next(k for k,u in enumerate(row[:-1]) if u)
        base[k]=[u/row[k] for u in row]
    assert len(base)==len(I)
    for k,row in reversed(list(base.items())):
        x[I[k]]=row[-1]-sum(w*x[j] for w,j in zip(row[:-1],I))
    return [str(v) for v in x]
def main():
    X=triple();C0,scale,d=vectors(X);A=C0[:,0]-C0[:,1];B0=C0[:,1]-C0[:,2]
    cert=json.loads(gzip.decompress((D/'monotone.json.gz').read_bytes()))
    path=D/'limites.json.gz'
    audit='--check' in sys.argv
    boundary=json.loads(gzip.decompress(path.read_bytes())) if audit else {}
    H=[]
    for name,F in [('social',np.vstack([A,-B0])),('reverse',np.vstack([-A,-B0]))]:
        lo,hi=verify(F,d,cert[name])
        if not audit:boundary[name]=construct(F,d,lo)
        y=[Q(v) for v in boundary[name]]
        w=[v/(lo.denominator*int(t)) for v,t in zip(y,d,strict=True)]
        assert min(w)==1 and max(w)==lo
        z=[sum(int(a)*b for a,b in zip(row,w) if a) for row in F]
        assert min(z)==0
        H.append(dict(target=name,infimum=str(lo),approx=fmt(lo),tight=z.count(0),inequalities=len(F),
            nonzero_multipliers=' '.join(str(j) for j,t in enumerate(cert[name][1]) if t)))
    print(H)
    if not audit:path.write_bytes(gzip.compress(json.dumps(boundary,separators=(',',':')).encode(),mtime=0))
    write('exact',H)
if __name__=='__main__':main()
