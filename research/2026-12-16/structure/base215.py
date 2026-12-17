"""C215. Stable keys, raw choice logits and the actual unrestricted tokens from the rep banks."""
import sys,csv,io,itertools,math,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
from fractions import Fraction as F
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'ancrage'))
from registre214 import points,U,sign,group,rnd
from base214 import source,checked
sys.path.insert(0,str(D))
MODELS=['sft','rlvr','qwen']
def save(name,s):
    data=s.encode()
    if '--check' in sys.argv:assert (D/name).read_bytes()==data,name
    else:(D/name).write_bytes(data)
def emit(name,H):
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=H[0].keys(),lineterminator='\n')
    w.writeheader();w.writerows(H);save(name+'.csv',s.getvalue())
def fetch(f):return list(csv.DictReader(io.StringIO((D/(f+'.csv')).read_text('utf8'))))
def dot(x,y):
    assert len(x)==len(y)
    return sum(a*b for a,b in zip(x,y))
@lru_cache(None)
def panels():
    H={}
    for m in MODELS:
        M=points(m)
        for i,j,h in itertools.product(range(24),range(2),range(2)):
            recall=int(all(M[i,j,h,r+str(t)][1]==(1 if (r=='recall')==(t==h) else -1) for t in (0,1) for r in ('recall','other')))
            for e,(a,b) in enumerate([('mask','blind'),('reg','tag')]):
                z=[M[i,j,h,r+str(t)] for r in [a,b] for t in [h,1-h]]
                assert len(set(x for x,y in z))==4 and all(x*y>0 for x,y in z)
                H[m,i,e,j,h]=tuple(x for x,y in z),recall
    assert len(H)==576
    return H
def edges():
    H=panels()
    for (m,i,e,j,h),(x,p) in H.items():
        t=[e,j,h]
        for k,r in enumerate(['evidence','letter','position']):
            if t[k]:continue
            u=t.copy();u[k]=1
            y,q=H[m,i,*u]
            key=dict(m=m,l='fr' if i<12 else 'en',i=i,e=e,j=j,h=h,axis=r,recall=int(p*q))
            yield key,x,y
