"""Relecture des certificats publiés. Python standard, nombres dyadiques exacts."""
from pathlib import Path
import gzip, json, hashlib, sys, re
from fractions import Fraction as F
D=Path(__file__).resolve().parent
def read(name):return json.loads((D/(name+'.json')).read_text(encoding="utf-8"))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def origins(p):
    q=D/p
    return q if q.exists() else D/p.replace('../origine/','../../2026-12-15/origine/')
for p,sha in read('tulu')['sources'].items():
    assert digest(origins(p))==sha,p
def both(p,q):
    # archived numbers are decimal round trips of exact FP32 values
    return sum((y-x)*F(v) for x,y,v in zip(p['sign'],q['sign'],p['train']['m'])),sum(abs(y-x) for x,y in zip(p['sign'],q['sign']))
records=read('radius')
assignment={r['id']:r for r in read('certificates') if r['offset']==0}
seen=0
for name in ['pythia','smol','third']:
    paths=sorted((D.parent/'prospectif'/'mesures').glob('new-'+name+'.json*'))
    data=b''.join(p.read_bytes() for p in paths)
    if name!='third':data=gzip.decompress(data)
    for t in json.loads(data)['cases']:
        id=name+'-'+t['mode']+'-'+str(t['seed'])
        cert,=[c for c in records if c['id']==id]
        U=cert['U']
        def label(p):
            return sum(1<<j for j,(s,x) in enumerate(zip(t['train'],p['sign'])) if ('vote: A.' in s)==(x==1))
        P=sorted(t['paths'],key=label)
        n=len(P)
        assert len(set(map(label,P)))==n
        a,b,d=cert['a'],cert['b'],cert['d']
        eps=F(a,U*b)
        assert float(eps)==cert['radius'] and eps>=0
        C=assignment[id]
        assert list(map(label,P))==C['labels'] and sorted(C['a'])==list(range(n))
        for i,p in enumerate(P):
            x=[F(v)*U for v in p['train']['m']]
            assert all(y.denominator==1 for y in x)
            x=list(map(int,x))
            old=sum(y*z for y,z in zip(x,p['sign']))
            for j,q in enumerate(P):
                now=sum(y*z for y,z in zip(x,q['sign']))
                length=sum(abs(u-v) for u,v in zip(p['sign'],q['sign']))
                assert d[j]-d[i]>=(now-old)*b-a*length
                slack=(C['r'][i]+C['c'][j])*U-now*C['scale']
                assert slack>=0 and (C['a'][i]!=j or slack==0)
        if eps:
            cycle=cert['support']
            assert id=='pythia-strong-61' and cycle==[48,52,120]
            gain=cost=0
            for i,j in zip(cycle,cycle[1:]+cycle[:1]):
                g,c=both(P[i],P[j])
                assert g+both(P[j],P[i])[0]<0
                gain+=g
                cost+=c
            assert gain/cost==eps==F(136331,2097152)
            print('rayon',eps,'cycle',cycle,'gain',float(gain))
        seen+=1
assert seen==len(records)==23
if '--certificates' not in sys.argv:
    rows=(D/'SHA256SUMS').read_text('utf8').splitlines()
    for line in rows:
        sha,p=line.split('  ')
        assert digest(D/p)==sha,p
    print(len(rows),'fichiers du manifeste vérifiés')
print(seen,'banques certifiées')
