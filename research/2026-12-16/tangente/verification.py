"""Verify every endpoint and every permutation of the three histories using decimal fractions."""
from fractions import Fraction as F
from pathlib import Path
import json,itertools,hashlib,gzip
D=Path(__file__).resolve().parent
def read(directory,filename):
    folder=D.parent/directory
    b=(folder/filename).read_bytes()
    assert hashlib.sha256(b).hexdigest()+'  '+filename in (folder/'SHA256SUMS').read_text('utf8').splitlines()
    return json.loads(gzip.decompress(b) if filename.endswith('.gz') else b,parse_float=F)
m=json.loads((D/'mesures.json').read_bytes(),parse_float=F)
t,=[v for v in read('prospectif','mesures/new-pythia.json.gz')['cases'] if v['n']==7 and v['mode']=='strong']
P={sum(1<<j for j,(s,y) in enumerate(zip(t['train'],p['sign'])) if ('vote: A.' in s)==(y==1)):p for p in t['paths']}
H=read('rotation','hybrides.json')['paths']
prior=read('stabilite','pas.json')
I=m['ids'];Y=m['rows'];summ=m['summary']
assert I==[48,52,120] and [y['i'] for y in Y]==I
Z=[P[i]['sign'] for i in I]
assert Z==[y['sign'] for y in Y]
def eq(a,b,tol=F(1,10**9)):assert abs(a-b)<tol,(a,b)
def dot(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
def diff(a,b):return [x-y for x,y in zip(a,b,strict=True)]
def norm(a):return max(map(abs,a))
def assign(v):
    assert len(v)==3 and all(len(row)==7 for row in v)
    own=sum(dot(a,b) for a,b in zip(v,Z))
    return {''.join(map(str,p)):sum(dot(v[i],Z[j]) for i,j in enumerate(p))-own for p in itertools.permutations(range(3))}
tables={}
def audit(label,v,target):
    q=assign(v)
    eq(q['120'],target)
    tables[label]={k:float(v) for k,v in q.items()}
    return q
audit('before',[y['path'][3] for y in Y],summ['before'])
audit('end',[y['path'][4] for y in Y],summ['end'])
audit('fixed',[y['fixed'] for y in Y],summ['frozen'])
eq(summ['frozen'],prior['steps'][3]['frozen_step'],F(1,10**6))
eq(summ['end'],prior['steps'][3]['actual'],F(1,10**6))
eq(summ['tangent'],summ['before']+sum(y['slope'] for y in Y))
for j in range(17):
    audit('fraction_'+str(j),[y['curve'][str(j)] for y in Y],summ['curve'][j])
for i,y in enumerate(Y):
    assert y['contrast']==diff(Z[(i+1)%3],Z[i])
    assert len(y['path'])==5
    for v,w in zip(y['path'],H[str(y['i'])]['real'],strict=True):
        assert norm(diff(v,w['real']))<F(1,10**6)
    assert abs(y['slope']-y['fd'])<max(1,abs(y['slope']))/10**4
    eq(y['slope'],sum(y['per_group'].values()))
    assert set(y['norm2'])==set(m['groups'])
    d=sum(y['norm2'].values())
    for a,v in y['norm2'].items():
        assert v>=0 and d>0
        for cond,part in [('only',v),('without',d-v)]:
            alpha=y['cells'][a][cond]['alpha']
            eq(alpha**2,part/d)
            assert 0<=alpha<=1
support=[]
for a in m['groups']:
    e=summ['groups'][a]
    eq(e['slope'],sum(y['per_group'][a] for y in Y))
    for label,method in itertools.product(['only','without'],['actual','control']):
        key=label+'_'+method
        audit(a+'_'+key,[y['cells'][a][label][method] for y in Y],e[key])
    u=F(1,100)
    use=e['only_actual']>u and e['without_actual']< -u
    beyond=use and e['only_control']< -u and e['without_control']>u
    support.append([a,use,beyond])
checks=dict(groups=support,all_permutations=tables,archive_error=[float(norm(diff(y['path'][4],P[y['i']]['train']['m']))) for y in Y])
print('all permutations',len(tables)*6,'support:',support,'archive errors',checks['archive_error'])
(D/'verification.json').write_bytes((json.dumps(checks,indent=2)+'\n').encode())
