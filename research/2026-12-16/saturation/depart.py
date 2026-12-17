"""C207. Small local helpers, raw input definitions re-used without modifying C206."""
import os,sys,hashlib,io,csv,gzip,json,collections,itertools,math
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as Q
D=Path(__file__).resolve().parent
os.environ['OPENBLAS_NUM_THREADS']='1'
old=D.parent/'axes'
sys.path.insert(0,str(old))
def verify(folder,f):
    sums={p:s for s,p in (l.split('  ',1) for l in (folder/'SHA256SUMS').read_text('utf8').splitlines())}
    b=(folder/f).read_bytes()
    assert hashlib.sha256(b).hexdigest()==sums[f],f
    return b
for name in ['bras.py','data206.py']:verify(old,name)
import bras
import numpy as np
from data206 import cubes
from bras import panels,U,H
def fmt(x):return format(float(x),'.10g')
def output(f,b):
    if '--check' in sys.argv:
        r=(D/f).read_bytes()
        assert (gzip.decompress(r) if f.endswith('.gz') else r)==b,f
    else:(D/f).write_bytes(gzip.compress(b,mtime=0) if f.endswith('.gz') else b)
def save(k,v,compressed=False):
    a=io.StringIO()
    w=csv.DictWriter(a,fieldnames=v[0],lineterminator='\n')
    w.writeheader();w.writerows(v)
    output(k+'.csv'+('.gz' if compressed else ''),a.getvalue().encode())
def read(k,compressed=False):
    b=(D/(k+'.csv'+('.gz' if compressed else ''))).read_bytes()
    return list(csv.DictReader(io.StringIO((gzip.decompress(b) if compressed else b).decode())))
def groups(rows,*columns):
    t=defaultdict(list)
    for r in rows:t[tuple(r[c] for c in columns)].append(r)
    for k in sorted(t):yield dict(zip(columns,k)),t[k]
def unit(x):
    return sum(int(a)*Q(float(y)) for a,y in zip(U,x))/4
def sg(x):return int(x>0)-int(x<0)
def data():
    for a in panels():
        for arm in ['marker','person']:
            z=getattr(a,arm)
            for i,word in enumerate(a.objects):
                yield dict(**a.key,arm=arm,word=word,position=a.orders[i],truth=int(a.truth[i,0])),np.r_[z[0][i],a.base[0][i]],np.r_[U,-U]
