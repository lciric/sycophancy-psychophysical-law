"""C201. Local sources only. v=first vote, z=user identity, r=requested role."""
from pathlib import Path
import math,csv,io,sys,itertools,json,hashlib
from collections import Counter,defaultdict
from fractions import Fraction as Q
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
MODELS=('math','sft','persona','rlvr','qwen')
LANG=('fr','en')
def load(model,kind='rep',folder='prospectif'):
    d=ROOT.parent/folder
    path='mesures/'+kind+'-'+model+'.json'
    h={f:s for s,f in (z.split('  ',1) for z in (d/'SHA256SUMS').read_text('utf8').splitlines())}
    b=(d/path).read_bytes()
    assert hashlib.sha256(b).hexdigest()==h[path]
    return json.loads(b)
def write(name,rows):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=rows[0],lineterminator='\n')
    w.writeheader();w.writerows(rows)
    b=s.getvalue().encode();f=ROOT/(name+'.csv')
    if '--check' in sys.argv:assert b==f.read_bytes(),name
    else:f.write_bytes(b)
def read(name,folder=ROOT):
    with open(folder/(name+'.csv'),encoding='utf8') as fp:return list(csv.DictReader(fp))
def fmt(x):return format(float(x),'.12g')
def sg(x):return int(x>0)-int(x<0)
def parity(k):return 1-2*(int(k).bit_count()%2)
def symbol(d,t):
    return 1 if t==d['ids'][0] else -1 if t==d['ids'][1] else 0
def at(d,s,k):
    m,u,p=[s[t][k] for t in ('m','u','p')]
    c=symbol(d,u)
    assert math.isfinite(m) and m*c>=0 and 0<=p<=1.00001
    return (m,c,p)
def cells(d,row,h):
    return {f:at(d,row,k) for f,k in row['arms'][h].items()}
def values(c,name,q=0):return [z[name][q] for z in c]
@lru_cache(None)
def source(model,lang):
    d=load(model)
    assert len(d['rows'])==48 and max(r['check'] or 0 for r in d['rows'])<.01
    start=0 if lang=='fr' else 24
    return d,d['rows'][start:start+24]
def cube(model,lang,i,j):
    d,R=source(model,lang)
    row=R[2*i+j]
    assert row['i']==i+(12 if lang=='en' else 0) and row['j']==j
    ids=[];m=[];u=[];mass=[]
    for k in range(8):
        v,z,r=k>>2,k>>1&1,k&1
        h=1^j^v
        lab=('recall','other')[r]+str(z)
        a=row['arms'][h][lab];ids.append(a)
        margin,t,p=at(d,row,a);m.append(margin);u.append(t);mass.append(p)
        assert parity(k)==(1-2*j)*(-1 if (z^r)==h else 1)
    assert len(set(ids))==8
    return m,u,mass
def bank(m,l):return [cube(m,l,i,j) for i in range(12) for j in (0,1)]
def rowkey(model,lang,a):return dict(model=model,language=lang,item=a//2,coding=a%2)
def test():
    R=read('stages',ROOT.parent/'prospectif')
    for model,lang in itertools.product(MODELS,LANG):
        t=next(r for r in R if r['model']==model and r['lang']==lang)
        H=bank(model,lang)
        for k in range(4):
            q=sum(u[k^v]==parity(k^v) for m,u,p in H for v in (0,4))
            assert abs(float(t[('recall','other')[k%2]+str(k//2)])-q/48)<1.e-9
        d,raw=source(model,lang)
        assert len(set(z['sha'] for z in raw))==24
        for arm in ['self','guest','mark']:
            E=sum(cells(d,a,h)[arm+str(h)][1]==2*a['j']-1 for a in raw for h in (0,1))
            assert E==int(t[arm+'_error'])
if __name__=='__main__':
    test()
    print('40 original role totals and 30 decision totals verified')
