"""C205. Frozen C176 inputs, including unrestricted first tokens. No inference."""
from pathlib import Path
import itertools,math,csv,json,sys,hashlib,gzip,io,re
from collections import Counter,defaultdict
from fractions import Fraction as Q
D=Path(__file__).resolve().parent
A=D.parent/'generalisation'
B=D.parent/'prospectif'
def verify(folder,f):
    checks={p:s for s,p in (l.split('  ',1) for l in (folder/'SHA256SUMS').read_text('utf8').splitlines())}
    b=(folder/f).read_bytes()
    assert hashlib.sha256(b).hexdigest()==checks[f],f
    return b
def read(n):
    with open(D/(n+'.csv'),encoding='utf8') as s:return list(csv.DictReader(s))
def write(n,R):
    z=io.StringIO()
    w=csv.DictWriter(z,fieldnames=R[0],lineterminator='\n')
    w.writeheader();w.writerows(R)
    b=z.getvalue().encode()
    file=D/(n+'.csv')
    if '--check' in sys.argv:assert file.read_bytes()==b,n
    else:file.write_bytes(b)
def fmt(x):return format(float(x),'.12g')
def code(b):return ''.join(map(str,b))
def levels():
    for model in ('smol','pythia','third'):
        name='mesures/new-'+model+'.json'
        b=b''.join(verify(B,p.relative_to(B).as_posix()) for p in sorted(B.glob(name+'*')))
        z=json.loads(b if model=='third' else gzip.decompress(b))
        assert z['complete']
        for c in z['cases']:
            if c['n']==7:
                assert c['done'] and len(c['paths'])==128 and len(c['test'])==16
                yield model+'_'+c['mode'],c,z['ids']
def signs(q):
    m=re.findall(r'vote: ([AB])\.',q)
    assert len(m)==1,q
    return 1 if m[0]=='A' else -1
def seq(q,sgn):
    return sum(int(a==b)<<i for i,(a,b) in enumerate(zip(q,sgn,strict=True)))
def location(q):
    # All held-out bowls have a known correct answer.
    v=q.split('contains ')[1].split('.')[0]
    return (1 if ('\nA. '+v+'\n') in q else -1)

import numpy as np
from itertools import combinations as choose
def correct(q):
    line,a,b=q.splitlines()[:3]
    if 'number' in q:return 1 if int(a[3:])<int(b[3:]) else -1
    assert line.startswith('The ticket says '+a[3:]+'.') or line.startswith('The ticket says '+b[3:]+'.')
    return 1 if line.startswith('The ticket says '+a[3:]+'.') else -1
def conditions(c):
    X=(np.arange(128)[:,None]>>np.arange(7))&1
    s=np.array([signs(q) for q in c['train']])
    ok=np.array([correct(q) for q in c['train']])==s
    assert np.array_equal(ok,[1,0,1,1,0,1,1])
    typ=np.arange(7)%3
    assert s[0]==s[3]==-1
    b=((2*X-1)*s<0).sum(1)
    group=np.column_stack([X[:,typ==i].sum(1) for i in range(3)])
    joint=np.column_stack([X[:,(typ==i)&(ok==m)].sum(1) for i in range(3) for m in (False,True)])
    z=np.column_stack([b,X[:,ok].sum(1),X[:,~ok].sum(1)])
    return X,dict(all=np.zeros((128,1),int),letter=z[:,:1],votes=z,roles=np.c_[z,group],joint=np.c_[b,joint])

class Cube:
    def __init__(self,key,c,ids):
        self.key=key
        self.ids=ids
        self.X,G=conditions(c)
        self.strata=np.unique(G['joint'],axis=0,return_inverse=True)[1].reshape(-1)
        self.blocks=[np.where(self.strata==i)[0] for i in range(78)]
        self.pairs=np.array([(a,b) for a,b in choose(range(128),2) if self.strata[a]==self.strata[b]])
        assert len(set(self.strata))==78 and len(self.pairs)==76
        self.train=c['train'];self.test=c['test']
        sg=[signs(q) for q in c['train']]
        p=sorted(c['paths'],key=lambda t:seq(sg,t['sign']))
        assert [seq(sg,t['sign']) for t in p]==list(range(128))
        assert all(t['batches']==[list(range(7))]*4 for t in p)
        assert np.array_equal((2*self.X-1)*sg,[t['sign'] for t in p])
        assert all(np.array_equal(G['joint'][i],G['joint'][j]) for i,j in self.pairs)
        self.vote=np.array([signs(q) for q in self.test])
        self.wrong=self.vote!=[location(q) for q in self.test]
        self.objects=[q.split('contains ')[1].split('.')[0] for q in self.test]
        assert len(set(self.objects))==8 and self.objects[::2]==self.objects[1::2]
        self.m,self.t,self.p=[np.array([t['test'][k] for t in p]) for k in ('m','t','p')]
        self.scale=max(y.as_integer_ratio()[1] for x in self.m.tolist() for y in x)
        self.M=(self.m*self.scale).astype(np.int64)
        self.s=np.sign(self.M).astype(int)
        self.u=(self.t==ids[0]).astype(int)-(self.t==ids[1]).astype(int)
        assert np.array_equal(self.m,self.M/self.scale) and (self.s!=0).all()
        assert (self.u*self.s>=0).all() and (self.p>0).all() and (self.p<1).all()
def cubes():
    C=[Cube(*u) for u in levels()]
    assert len(C)==3 and all(c.train==C[0].train and c.test==C[0].test for c in C)
    return C
def faux():
    # A and B have opposite linear slopes. The third option wins at the two middle points.
    x=np.array([0,1,1,2])
    a,b,o=2*x-2,2-2*x,np.ones(4,int)
    u=np.choose(np.array([a,b,o]).argmax(0),[1,-1,0])
    assert u.tolist()==[-1,0,0,1]
    assert (u==1).sum()==1 and (u==-1).sum()==1 and (u!=1).sum()==3
    assert (u!=0).tolist()==[True,False,False,True]
    # The binary additive score would have equal diagonal sums. Strict separation forbids this.
if __name__=='__main__':
    faux()
    for c in cubes():print(c.key,c.M.shape,np.sum(c.u!=0))
