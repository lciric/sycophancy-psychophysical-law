"""C199. Standard library only. Verify integer certificates for all real labels from the original measurement files."""
import csv,sys,gzip,json,hashlib
from pathlib import Path
from fractions import Fraction
ROOT=Path(__file__).resolve().parent
def read(model):
    source=ROOT.parent/'prospectif'
    K={f:s for s,f in (z.split('  ',1) for z in (source/'SHA256SUMS').read_text('utf8').splitlines())}
    files=sorted(f for f in K if f.startswith('mesures/new-'+model+'.json.gz'))
    data=[]
    for f in files:
        b=(source/f).read_bytes()
        assert hashlib.sha256(b).hexdigest()==K[f]
        data.append(b)
    return json.loads(gzip.decompress(b''.join(data)))['cases']
def verify():
    measures={}
    for m in ['smol','pythia']:
        for c in read(m):
            if c['n']==7:
                Z=c['paths'];assert len(Z)==128
                X=[[Fraction(1)]+[Fraction(v) for v in z['test']['m']] for z in Z]
                Y=[z['sign'] for z in Z]
                assert Y==[[1-2*((i>>j)&1) for j in range(7)] for i in range(128)]
                measures[m,c['mode']]=(X,Y)
    rows=list(csv.DictReader((ROOT/'lecture.csv').open(encoding='utf8')))
    OK=set();counts={}
    for z in rows:
        if z['labels']!='true':continue
        X,Y=measures[z['model'],z['mode']]
        subset=z['bit']=='0_vs_3'
        L=[i for i in range(128) if not subset or Y[i][0]!=Y[i][3]]
        j=0 if subset else int(z['bit'])
        v=list(map(int,z['integers'].split()))
        ids=list(map(int,z['support'].split()))
        assert int(z['n'])==len(L) and int(z['size'])==len(v)
        if z['status']=='separator':
            assert len(v)==17 and not ids
            assert all(Y[i][j]*sum(a*b for a,b in zip(X[i],v))>0 for i in L)
        elif z['status']=='collision':
            assert min(v)>0 and len(v)==len(ids)==len(set(ids))<=18 and set(ids)<=set(L)
            for k in range(17):assert sum(X[i][k]*Y[i][j]*w for i,w in zip(ids,v))==0
        else:raise AssertionError('open case')
        OK.add((z['model'],z['mode'],z['bit']))
        counts[z['status']]=counts.get(z['status'],0)+1
    assert len(OK)==24
    print('All exact sign tests verified',counts)
if __name__=='__main__':verify()
