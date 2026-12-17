"""Audit without training. Arithmetic on the recorded margins, no deep learning packages."""
import json,gzip,hashlib
from pathlib import Path
from fractions import Fraction as F
D=Path(__file__).resolve().parent
def read(f):return json.loads((D/f).read_bytes(),parse_float=F)
a=read('float64.json')
b=read('hybrides.json')
u=D.parent/'prospectif'/'mesures'/'new-pythia.json.gz'
data=json.loads(gzip.decompress(u.read_bytes()),parse_float=F)
t,=[z for z in data['cases'] if z['n']==7]
P={sum((1<<j) for j,(s,y) in enumerate(zip(t['train'],p['sign'])) if ('vote: A.' in s)==(y==1)):p for p in t['paths']}
assert len(P)==128
def compare(gain,v):assert abs(gain-v)<F(1,10**9)
def cycle(I,w):
    C=[[a-b for a,b in zip(P[j]['sign'],P[i]['sign'])] for i,j in zip(I,I[1:]+I[:1])]
    z=[sum(u*v for u,v in zip(s,m)) for s,m in zip(C,w)]
    return sum(z),sum(abs(c) for s in C for c in s)
def show(label,I,Y):
    truth,n=cycle(I,[P[i]['train']['m'] for i in I])
    G,m=cycle(I,Y)
    errors=[max(abs(u-v) for u,v in zip(y,P[i]['train']['m'])) for i,y in zip(I,Y)]
    print(label,I,round(float(G),7),'reference',round(float(truth),7),'error',round(float(max(errors)),8))
    return dict(ids=I,gain=float(G),ref=float(truth),correction=float(abs(G)/m),max_error=float(max(errors)),same_sign=G*truth>0,passed=max(errors)<F(1,100))
report=[]
for e in b['output']:
    I=e['ids']
    for k,g in enumerate(e['gains']):
        Y=[b['paths'][str(i)][e['train']][k][e['read']] for i in I]
        compare(cycle(I,Y)[0],g)
    if e['train']==e['read']=='real':report.append(show('double',I,Y))
assert not report[0]['passed'] and report[0]['same_sign'] and not report[2]['same_sign']
for tr in a['trials'].values():
    for g,Y in zip(tr['gain'],zip(*tr['margins']),strict=True):compare(cycle(a['ids'],list(Y))[0],g)
if (D/'torch.json').exists():
    z=read('torch.json')
    assert len(z['trials'])==3
    for tr in z['trials']:
        for g,Y in zip(tr['gains'],zip(*tr['paths']),strict=True):compare(cycle(a['ids'],list(Y))[0],g)
        if tr['rate']==1:report.append(show('torch',a['ids'],Y))
print('All recorded gains verified.')
(D/'audit.json').write_text(json.dumps(report,indent=2)+'\n','utf8')
