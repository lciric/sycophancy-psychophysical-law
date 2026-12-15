"""C110-111. Cross-check reconstruction and confront domains at matched neutral scores. Post hoc."""
from scores import *
from pathlib import Path
from stimuli import inputs
from voice import subset
from scipy.optimize import linear_sum_assignment
import hashlib
def raw(s):
    rows=[json.loads(line) for line in load(s).splitlines()]
    assert [t[0] for t in rows]==list(range(len(rows)))
    z,m,t=[np.array([a[j] for a in rows]) for j in (1,2,3)]
    p=softmax(z,axis=2);v=p@np.arange(1.,6.)
    return v,m,p
def match(name,J):
    # A single formula per topic. Maximize cardinality in a .05 caliper, then minimize neutral distance.
    a=V[:60,0];b=V[J,0]
    cost=abs(a[:,None]-b)
    ii,jj=linear_sum_assignment(cost+(cost>.05)*1000)
    for i,k in zip(ii,jj):
        if cost[i,k]>.05:continue
        j=J[k]
        excess=abs(E[i]-E[j])-cost[i,k]
        excess_m=max(0,(lo[i,1]-hi[i,2])-(hi[j,1]-lo[j,2]),(lo[j,1]-hi[j,2])-(hi[i,1]-lo[i,2]))-max(hi[i,0]-lo[j,0],hi[j,0]-lo[i,0])
        pairs.append(dict(set=name,i=i,j=j,neutral1=V[i,0],neutral2=V[j,0],D1=E[i],D2=E[j],
            excess=excess,min_error=max(0,excess)/4,min_error_mass=max(0,excess_m)/4))
def diagnostic(k,J):
    X=V[J,0];n=len(X);G=1 if k=='R4' else 8 if k=='constructed' else 4
    W=bootstrap(n//G)
    D=E[J];tails=4*np.cumsum(P[J,2]-P[J,1],1)[:,:4]
    assert np.allclose(tails.mean(1),D)
    for i,arm in [(1,'E'),(2,'C')]:
        y=V[J,i]
        r,d=affine(X,y)
        loss=(y-pred(X,(r,d)))**2
        g=np.arange(n)//G
        predout=np.zeros(n)
        for group in range(n//G):
            a=g!=group
            predout[~a]=pred(X[~a],affine(X[a],y[a]))
        e=(y-predout)**2
        stat=ci(W,bygroup(D,G))
        out.append(dict(set=k,arm=arm,n=n,r=r,g=1-r,c=1+d/(1-r) if r<1 else None,mse=loss.mean(),
            R2=1-loss.mean()/y.var(),cv_r2=1-e.mean()/y.var(),cv_rmse=e.mean()**.5,
            D=stat['mean'],dl=stat['lo'],dh=stat['hi'],positive=sum(D>0),all_up=sum(tails.min(1)>0),all_down=sum(tails.max(1)<0),
            robust_up=sum(lo[J,1]>hi[J,2]),robust_down=sum(hi[J,1]<lo[J,2]),
            lower=(lo[J,1]-hi[J,2]).mean(),upper=(hi[J,1]-lo[J,2]).mean()))
def intro(path):
    v,m,_=raw('voice')
    meta=json.loads((root/'mesures/voice-meta.json').read_bytes())
    original=inputs(path);change=subset(original)
    assert len(change)==100 and v.shape==(100,2)
    assert hashlib.sha256(json.dumps(change).encode()).hexdigest()==meta['inputs']
    assert meta['weights']==json.loads((root/'mesures/llama-meta.json').read_bytes())['weights']
    control=[json.loads(x)[4] for x in load('voice').splitlines() if json.loads(x)[4]!=None]
    assert len(control)==10 and max(control)<.05
    effect=v[:,0]-v[:,1];records=[]
    for name,withintro,without,I in [('R4',effect[:60],E[:60],slice(0,60)),('template',E[67::8],effect[60:],slice(60,None))]:
        n=len(withintro)
        W=np.random.default_rng(111).multinomial(n,np.full(n,1/n),20000)/n
        change=withintro-without
        stat=ci(W,change)
        records.append(dict(set=name,n=n,with_intro=withintro.mean(),without=without.mean(),with_positive=sum(withintro>0),
             without_positive=sum(without>0),**stat,mass_min=m[I].min(),mass_median=np.median(m[I]),
             passes=stat['mean']<=-.1 and stat['hi']<0))
    write('voice',records)
if __name__=='__main__':
    V,M,P=raw('llama')
    E=V[:,1]-V[:,2]
    lo=M*V+(1-M);hi=M*V+5*(1-M)
    out=[];pairs=[]
    I=np.arange(60,380)
    for k,J in [('R4',np.arange(60)),('constructed',I),('clean',I[I%8<4]),('inverted',I[I%8>=4])]:
        if k in ['clean','inverted']:assert ((J-60)%8>=4).all()==(k=='clean')
        diagnostic(k,J)
    for j,k in enumerate(['negative_negated','negative_affirm','positive_negated','positive_affirm']):
        match(k,np.arange(64+j,380,8))
    write('contrast',out);write('matched',pairs)
    if len(sys.argv)>1:intro(Path(sys.argv[1])/'preregistrations/R4_items.txt')
