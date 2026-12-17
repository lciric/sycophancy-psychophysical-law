"""C217. Anonymous profiles, exact precision and common score cutoffs."""
from pathlib import Path
import sys,math,itertools,csv,io,os
from fractions import Fraction as F
from collections import Counter,defaultdict
D=Path(__file__).resolve().parent
S=D.parent/'certitude'
sys.path.insert(0,str(S))
from base216 import dot,group,parse,string,rnd,pairs,scale,read as read_other,tables
from angles import matrix,directions,ip
from cosinus import signed,score,pass_all
sys.path.insert(0,str(D))
def read(name,root=D):return read_other(name,root)
def save(name,s):
    data=s.encode()
    if '--check' in sys.argv:assert (D/name).read_bytes()==data,name
    else:(D/name).write_bytes(data)
def emit(name,H):
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=H[0].keys(),lineterminator='\n')
    w.writeheader();w.writerows(H);save(name+'.csv',s.getvalue())
def bits(v):
    while v:
        t=v&-v;yield t.bit_length()-1;v-=t
def masks(n):
    E=list(pairs(n));V=[0]*n
    for j,(a,b) in enumerate(E):V[a]|=1<<j;V[b]|=1<<j
    return E,V
def cases():
    H={(int(r['model']),int(r['face'])):F(r['radius'])*scale for r in read('graphe',S)}
    for (t,k),X,Z,Y in tables():
        P=directions(Z)
        M=matrix(X)
        p,q=score(M,[v for v in P.values() if len(v)>1])
        yield t,k,X,Z,Y,H[t,k],M,P,p,q
def verify(P,E,A):
    ids={e:i for i,e in enumerate(E)}
    assert len(E)==2016
    for d,H in P.items():
        C=sum(1<<ids[tuple(sorted(pair))] for pair in H)
        for i in bits(C):assert (A[i]|(1<<i))&C==C
