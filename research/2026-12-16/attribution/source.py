"""C210. Use the packed raw files and the validated arm maps of C208 and C209."""
from pathlib import Path
import math,sys,io,csv,json,itertools,hashlib
from fractions import Fraction as F
from functools import lru_cache
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'persistance'))
import commun
from commun import checked,data,mean,group,roles,both,rnd,sign,sig
def save(f,text):
    b=text.encode();p=D/f
    if '--check' in sys.argv:assert b==p.read_bytes(),f
    else:p.write_bytes(b)
def write(f,R):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=R[0],lineterminator='\n')
    w.writeheader();w.writerows(R)
    save(f+'.csv',s.getvalue())
@lru_cache(None)
def archive():
    Z={}
    for v in commun.read():
        idx=tuple(v[k] for k in ['lot','lang','cue','place','i','j','h'])
        g=Z.setdefault(idx,{})
        assert v['model'] not in g
        g[v['model']]=v
    for g in Z.values():assert set(g)=={'sft','rlvr','qwen'}
    for lot in ['cross','rep']:
        A,B=[json.loads(checked('mesures/'+lot+'-'+m+'.json')) for m in ['sft','rlvr']]
        assert A['ids']==B['ids'] and len(A['rows'])==len(B['rows'])
        assert all(all(x[k]==y[k] for k in ['sha','arms','i','j']) for x,y in zip(A['rows'],B['rows']))
    return Z
