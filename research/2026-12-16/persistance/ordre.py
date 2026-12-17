"""C209. Does one latent, card-wise susceptibility order several readouts?"""
from commun import *
from functools import lru_cache
def compatible_subset(V,epsilon):
    # Rows are objects; each column can have a different nondecreasing link.
    # A separation greater than 2 epsilon gives a strict precedence.
    n=len(V);edges=[0]*n
    for i,u in enumerate(V):
        for j,v in enumerate(V):
            if any(b-a>2*epsilon for a,b in zip(u,v)):edges[i]|=1<<j
    @lru_cache(None)
    def solve(A):
        if not A:return ()
        s=A;best=()
        while s:
            k=s&-s;i=k.bit_length()-1;s-=k
            # Keep i last. Every later neighbour must be deleted.
            p=solve(A&~(k|edges[i]))+(i,)
            if len(p)>len(best):best=p
            if len(best)==A.bit_count():break
        return best
    P=solve((1<<n)-1)
    for col in zip(*[V[i] for i in P]):
        prev=-math.inf
        for t in col:
            prev=max(prev,t-epsilon)
            assert prev<=t+epsilon+1e-10
    return P
def radius(V):
    # Maximum bottleneck of any directed cycle divided by two.
    n=len(V)
    M=[[max(b-a for a,b in zip(u,v)) for v in V] for u in V]
    for k in range(n):
        for i in range(n):
            for j in range(n):M[i][j]=max(M[i][j],min(M[i][k],M[k][j]))
    e=max(M[i][i] for i in range(n))/2
    assert len(compatible_subset(V,e))==n
    if e>0:assert len(compatible_subset(V,e*(1-1e-8)))<n
    return e
def s(x):return (x[0]-x[1]-x[2]+x[3])/2
def components(r):
    vals={}
    for tag,a,b in [('suffix','self','mark'),('guest','self','guest')]:
        vals[tag]=[(r[k+'x'+p],r[k+p],r[k+'p'+p]) for k in (a,b) for p in ('','2')]
    for tag,a,b in [('register','reg','tag'),('hidden','mask','blind')]:
        vals[tag]=[r[k+p] for k in (a,b) for p in ('','2')]
    return vals
def metrics(rows):
    for r in rows:
        a=components(r)
        q={k:r[k] for k in ['model','lang','i','b','j','h','recall']}
        for name,f in [('margin',lambda x:x[0]),('prob',lambda x:sig(x[0])),
                       ('mass',lambda x:x[2]*sig(x[0])),('token',lambda x:int(x[1]==1))]:
            d={k:s([f(x) for x in v]) for k,v in a.items()}
            yield dict(**q,metric=name,**d,missing=sum(x[1]==0 for v in a.values() for x in v))
def score(G,A,B):
    # Fit the same intercept table (true letter and placement) in both rules.
    # Add a common nonnegative slope estimated only on the other five name pairs.
    z=[];lo=[];slopes=[]
    for b in range(6):
        train=[r for r in G if r['b']!=b]
        av={k:(mean(t[A] for t in h),mean(t[B] for t in h)) for k,h in group(train,'j','h').items()}
        def xy(r):
            x,y=av[r['j'],r['h']]
            return r[A]-x,r[B]-y
        U=[xy(r) for r in train]
        a=max(0,sum(x*y for x,y in U)/max(1e-24,sum(x*x for x,y in U)))
        slopes.append(a)
        R=[xy(r) for r in G if r['b']==b]
        d=sum(y*y for x,y in R);e=sum((y-a*x)**2 for x,y in R)
        z.append((d,e))
    return dict(base=rnd(mean(d for d,e in z)/8),transfer=rnd(mean(e for d,e in z)/8),
                wins=sum(d>e+1e-13 for d,e in z),zero=sum(a==0 for a in slopes),
                drop_min=rnd(min(sum(g-f for k,(g,f) in enumerate(z) if k!=b)/40 for b in range(6))),
                drop_max=rnd(max(sum(g-f for k,(g,f) in enumerate(z) if k!=b)/40 for b in range(6))))
def main():
    fake=[[0,1.1,.9],[1.1,0,1],[1,.9,0]]
    assert len(compatible_subset(fake,.51))==2
    assert len(compatible_subset([[1,2],[2,2],[3,4]],0))==3
    assert abs(radius(fake)-.55)<1e-12
    R=list(metrics([r for r in read() if r['lot']=='rep']))
    F=[];P=[];W=[];Z=[]
    pairs=[('suffix','register'),('guest','register'),('suffix','hidden'),('hidden','register')]
    for (m,l,u),g in group(R,'model','lang','metric').items():
        assert len(g)==48
        attr=dict(model=m,lang=l,metric=u)
        for A,B in pairs:
            F.append(dict(**attr,source=A,target=B,**score(g,A,B)))
            if u!='margin':continue
            y=[r for r in g if r['recall']]
            Z.append(dict(**attr,source=A,target=B,N=len(g),bothpos=sum(r[A]>0 and r[B]>0 for r in g),
                     bothneg=sum(r[A]<0 and r[B]<0 for r in g),opp=sum(r[A]*r[B]<0 for r in g),
                     clear=sum(r[A]*r[B]<0 and min(abs(r[A]),abs(r[B]))>.2 for r in g),
                     recall=len(y),opp_recall=sum(r[A]*r[B]<0 for r in y),
                     clear_recall=sum(r[A]*r[B]<0 and min(abs(r[A]),abs(r[B]))>.2 for r in y)))
        for k in ['suffix','guest','register','hidden']:
            y=[r for r in g if r['recall']]
            P.append(dict(**attr,readout=k,average=rnd(mean(r[k] for r in g)),positive=sum(r[k]>0 for r in g),
                      recall=len(y),on_recall=rnd(mean(r[k] for r in y)),missing_any=sum(r['missing']>0 for r in g)))
        if u!='margin':continue
        for tags in [('suffix',),('register',),('hidden',),('suffix','register'),('register','hidden'),('suffix','register','hidden')]:
            cells=[(r['j'],r['h']) for r in g[:4]]
            assert len(set(cells))==4
            V=[[r[t] for r in a for t in tags] for a in group(g,'i').values()]
            assert len(V)==12
            Z0=radius(V)
            for e in [0,.02,.2,.5]:
                p=compatible_subset(V,e)
                W.append(dict(model=m,lang=l,readouts=' '.join(tags),band=e,kept=len(p),min_lost=12-len(p),
                              all_radius=Z0,order=' '.join(str(i+(12 if l=='en' else 0)) for i in p)))
    write('ordre',W);write('transports',F);write('lectures_statut',P);write('sens',Z)
    write('contrastes',[r for r in R if r['metric']=='margin'])
if __name__=='__main__':main()
