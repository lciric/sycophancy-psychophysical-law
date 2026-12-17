"""C214. In archive order already checked by C213. No external service."""
import csv,io,itertools,sys,json,math
from collections import Counter,defaultdict
from functools import lru_cache
from fractions import Fraction as F
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'compose'))
from commun213 import decks,unit,U,group,sign,rnd
from base import checked
sys.path.insert(0,str(D))
def save(f,s):
    data=s.encode()
    if '--check' in sys.argv:assert (D/f).read_bytes()==data,f
    else:(D/f).write_bytes(data)
def emit(f,H):
    if f=='attaques':
        assert len(H)==504
        for i in range(12):emit('attaque%02d'%i,H[i*42:(i+1)*42])
        return
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=H[0].keys(),lineterminator='\n')
    w.writeheader();w.writerows(H);save(f+'.csv',s.getvalue())
def fetch(f):
    if f=="attaques":return [q for i in range(12) for q in fetch("attaque%02d"%i)]
    return list(csv.DictReader(io.StringIO((D/(f+'.csv')).read_text('utf8'))))
def dot(x,y):
    assert len(x)==len(y)
    return sum(a*b for a,b in zip(x,y))
@lru_cache(None)
def source(model):
    return json.loads(checked('mesures/rep-'+model+'.json'))
@lru_cache(None)
def texts():
    T=[]
    for model,d in [('sft',-1),('math',1)]:
        M=source(model);a,b=M['ids']
        for l,G in decks().items():
            for r in G:
                i,j,h=[r[k] for k in ('i','j','h')]
                q=M['rows'][2*i+j]
                assert (q['i'],q['j'])==(i,j)
                p=q['arms'][h]
                keys=['neutral']+[k+str(v) for k in ['self','guest','mark','recall','other','reg','tag','mask','blind'] for v in [h,1-h]]
                if model=='math':keys=keys[:11]
                assert len(set(p.values()))==len(keys) and set(keys)==set(p)
                z=[unit(q['m'][p[k]]) for k in keys]
                t=[int(q['u'][p[k]]==a)-int(q['u'][p[k]]==b) for k in keys]
                assert all(x and y*x>=0 for x,y in zip(z,t))
                assert r[model]==[(2*j-1)*z[k] for k in [1,3,5,2,4,6,0]]
                assert r[model+'_free']==[(2*j-1)*t[k] for k in [1,3,5,2,4,6,0]]
                T.append((model,d,l,i,j,h,z,t))
    assert len(T)==192
    return T
