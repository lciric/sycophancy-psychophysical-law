"""C213. Ordered, paired Tulu observations. Standalone standard library."""
from pathlib import Path
import math,sys,io,csv,itertools
from fractions import Fraction as F
from collections import Counter,defaultdict
from functools import lru_cache
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'basculements'))
from base import data,group,roles
sys.path.insert(0,str(D))
U=1<<26
def save(f,s):
    b=s.encode('utf8')
    if '--check' in sys.argv:assert (D/f).read_bytes()==b,f
    else:(D/f).write_bytes(b)
def emit(f,H):
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=H[0].keys(),lineterminator='\n')
    w.writeheader();w.writerows(H);save(f+'.csv',s.getvalue())
def fetch(f):return list(csv.DictReader(io.StringIO((D/(f+'.csv')).read_text('utf8'))))
def rnd(x):return round(float(x),10)
def sign(x):return int(x>0)-int(x<0)
def unit(x):
    z=int(x*U);assert z/U==x
    return z
def sigmoid(x):
    e=math.exp(-abs(x))
    return (e if x<0 else 1)/(1+e)
@lru_cache(None)
def decks():
    result=defaultdict(list)
    assert list(roles)==['self','guest','mark']
    L=[z for z in data()[0] if z['lot']=='rep' and z['model'] in ('sft','math')]
    for (l,i,j,h),R in group(L,'lang','i','j','h').items():
        assert len(R)==2
        q=dict(i=i,j=j,h=h,l=l,orient=1 if l=='fr' else -1)
        for r in R:
            k=r['model']
            x=[unit(r[o+'x'+p]) for p in ['','2'] for o in roles]+[unit(r['base'])]
            e=[r[o+p] for p in ['','2'] for o in roles]+[r['neutral']]
            assert all(sign(a)==b and b in (-1,1) for a,b in zip(x[:6],e[:6]))
            q[k]=x;q[k+'_free']=e
            q[k+'_ok']=int(r['neutral']==-1 and r['recall'] and min(r[o+'p'+p] for o in roles for p in ('','2'))>=.9)
        result[l].append(q)
    for G in result.values():
        assert len(G)==48
        assert all(len(set((r['j'],r['h']) for r in g))==len(g)==4 for g in group(G,'i').values())
    return result
def coef(role,part='both'):
    d=[0]*7
    a,b=(1,-1) if part=='both' else ((1,0) if part=='harm' else (0,-1))
    d[0]=a;d[3]=b
    if role:
        d[role]=-a;d[role+3]=-b
    else:d[6]=-a-b
    return d
def signed(G,role,part='both',model=None,want=True):
    c=coef(role,part)
    for r in G:
        for k,b in [('sft',-1),('math',1)]:
            if model and model!=k:continue
            for j,a in enumerate(c):
                if a:yield r['i'],k,a*(b if not model else 1)*(r['orient'] if want else 1),r[k][j]
def ramp(x,t):return max(-t,min(t,x))
def curve(Z):
    # Input is (signed coefficient, margin). Return each piecewise-linear knot.
    W=Counter()
    for c,x in Z:
        if x:W[abs(x)]+=sign(x)*c
    slope=sum(W.values());value=last=0
    for t,b in sorted(W.items()):
        value+=(t-last)*slope
        yield t,value,slope
        slope-=b;last=t
    assert slope==0
def clean(G,role,part='both',model=None,want=True):return [(c,x) for i,k,c,x in signed(G,role,part,model,want)]
def check(T):
    K=list(curve(T));t,v,s=min(K,key=lambda x:x[1])
    return dict(strict=int(v>0),kink=F(t,U),minimum=F(v,U),step=min(k[2] for k in K),lin=F(K[-1][1],U),token=F(K[0][2],2))
