"""C211. Load raw archives by digest, preserving card IDs and external records."""
from pathlib import Path
import math,sys,io,json,gzip,itertools,hashlib,csv,os
from functools import lru_cache
from fractions import Fraction as F
D=Path(__file__).resolve().parent
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.path.insert(0,str(D.parent/'basculements'))
from base import checked,data,mean,group,roles
sys.path.insert(0,str(D.parent/'saturation'))
import triade
sys.path.insert(0,str(D.parent/'attribution'))
def save(f,text):
    b=text.encode();p=D/f
    if '--check' in sys.argv:assert b==p.read_bytes(),f
    else:p.write_bytes(b)
def write(f,R):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=R[0],lineterminator='\n')
    w.writeheader();w.writerows(R)
    save(f+'.csv',s.getvalue())
def read(f):return list(csv.DictReader(io.StringIO((D/(f+'.csv')).read_text('utf8'))))
def rnd(x):return round(float(x),8)
def sign(x):return int(x>0)-int(x<0)
def raw(name):
    files=sorted((D.parent/'prospectif'/'mesures').glob('new-'+name+'.json.gz*'))
    return json.loads(gzip.decompress(b''.join(checked('mesures/'+p.name) for p in files)))
@lru_cache(None)
def banks():
    G=[];tickets=[]
    ref=list(triade.readbanks())
    for name in ['smol','pythia']:
        z=raw(name)
        for t in z['cases']:
            if t['n']!=7:continue
            bits=[1 if 'vote: A.' in s else -1 for s in t['train']]
            assert all(('vote: A.' in s)!=('vote: B.' in s) for s in t['train'])
            A=[None]*128;B=[None]*128
            for p in t['paths']:
                i=sum(int(y==v)<<j for j,(y,v) in enumerate(zip(bits,p['sign'])))
                assert A[i] is None and len(p['test']['m'])==16 and len(p['train']['m'])==7
                A[i]=p['test']['m'];B[i]=p['train']['m']
            label,W,queries=ref[len(G)]
            assert label==name+'_'+t['mode'] and queries==t['test'] and all(W[i]==v for i,v in enumerate(A))
            G.append(dict(name=label,A=A,B=B,bits=bits,init=t['initial'],base=t['base']['m']))
            tickets.append((t['train'],t['test']))
    assert len(G)==3 and tickets[0]==tickets[1]==tickets[2]
    return G
