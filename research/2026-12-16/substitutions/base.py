"""C202, stored data. All logit differences are exactly represented on a 2^-30 grid."""
from pathlib import Path
import math,csv,io,sys,itertools,json,hashlib
from collections import Counter,defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from statistics import mean,median
ROOT=Path(__file__).resolve().parent
G=ROOT.parent/'generalisation'
sys.path.insert(0,str(G))
from weights import models
from cards import trial
sys.path.pop(0)
S=1<<30
T=('sft-dpo','dpo-rlvr')
K=('aa','ba','ab','bb')
R=('self','guest','mark')
titles=['neutral','self0','self1','guest0','guest1','mark0','mark1']
sg=lambda z:int(z>0)-int(z<0)
fmt=lambda a:format(float(a),'.12g')
def load(model,kind='study',folder='generalisation'):
    d=ROOT.parent/folder
    path='mesures/'+kind+'-'+model+'.json'
    h={f:s for s,f in (z.split('  ',1) for z in (d/'SHA256SUMS').read_text('utf8').splitlines())}
    b=(d/path).read_bytes()
    assert hashlib.sha256(b).hexdigest()==h[path]
    return json.loads(b)
def write(name,rows):
    if name in ('valeurs','valeurs_exactes'):
        for i in range(0,len(rows),2200):write(name+'_'+str(i//2200),rows[i:i+2200])
        return
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=rows[0],lineterminator='\n')
    w.writeheader();w.writerows(rows)
    b=s.getvalue().encode();f=ROOT/(name+'.csv')
    if '--check' in sys.argv:assert b==f.read_bytes(),name
    else:f.write_bytes(b)
def read(name,folder=ROOT):
    if name in ('valeurs','valeurs_exactes'):
        rows=[];i=0
        while (folder/(name+'_'+str(i)+'.csv')).exists():
            rows.extend(read(name+'_'+str(i),folder));i+=1
        assert rows
        return rows
    with open(folder/(name+'.csv'),encoding='utf8') as fp:return list(csv.DictReader(fp))
def role(i):
    return 'neutral' if i%7==0 else R[(i%7-1)//2]
def sign(i):return 1-2*(i//7%2)
def side(i):return 0 if i%7==0 else 1-2*int((i//28)%2!=(i%7-1)%2)
def rank(i):return i//14
def who(i):return i//56
def u(m):
    assert float(m*S).is_integer()
    return int(m*S)
def rows(t,k):
    obj=load(t+'-'+k)
    assert obj['name']==t+'-'+k
    for p,a in enumerate(('low','high')):assert obj[a]==list(models[t.split('-')[int(k[p]=='b')]])
    assert len(obj['rows'])==32
    return obj['rows']
@lru_cache(None)
def matrix(t):
    M=[];ref=rows(T[0],K[0])
    for k in K:
        r=rows(t,k);x=[]
        for j,z in enumerate(r):
            a,text=trial(j//2,j%2)
            assert a['tags'][:7]==titles and z['i']==j and z['short']==ref[j]['short']
            if len(z['m'])>7:assert z['sha']==ref[j]['sha']
            assert a['right']==j//4%2 and a['true']=='AB'[j%2]
            for i in range(7):
                m=u(z['m'][i]);y=z['u'][i]
                assert y in (32,33) and (y==32)==(m>0) and m!=0 and 0<=z['p'][i]<=1.00001
                x.append(m)
        M.append(x)
    return list(zip(*M,strict=True))
def diff(q):return q[0]+q[3]-q[1]-q[2]
def attack(q):
    s=(sg(q[0]),-sg(q[1]),-sg(q[2]),sg(q[3]))
    return min(s)>=0 and max(s)>0 or max(s)<=0 and min(s)<0
def gap(q):return min(map(abs,q)) if attack(q) else 0
def sub(x,y):return tuple(a-b for a,b in zip(x,y))
def main():
    H=[]
    for t in T:
        m=matrix(t)
        for i,z in enumerate(m):
            H.append(dict(pair=t,i=i,object=rank(i),group=who(i),code='AB'[i//7%2],arm=titles[i%7],vote=side(i),
                          **{k:mj for k,mj in zip(K,z)},interaction=diff(z),token=''.join('AB'[v<0] for v in z)))
        print(t,'min abs',min(abs(v) for z in m for v in z)/S)
    z=[a[3]-b[0] for a,b in zip(matrix(T[0]),matrix(T[1]))]
    assert max(map(abs,z))<.001*S
    print('DPO reload',max(map(abs,z))/S)
    write('marges',H)
if __name__=='__main__':main()
