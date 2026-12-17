"""C208. Separation of exchange detection and direction. Exact integer certificates."""
from base import *
from fractions import Fraction as F
sys.path.insert(0,str(D.parent/'saturation'))
import triade
def banks():
    for n,M,q in triade.readbanks():
        unit=2**(19 if n.startswith('smol') else 22)
        X={i:[int(t*unit) for t in a] for i,a in M.items()}
        assert all([t/unit for t in X[i]]==M[i] for i in X)
        R=list(triade.edges(X))
        yield n,unit,[d for i,j,y,d in R if y],[d for i,j,y,d in R if not y]
def det(u,v):return u[0]*v[1]-u[1]*v[0]
def sq(u):return u[0]*u[0]+u[1]*u[1]
def inside(T,G):
    # A rival in conv(+-T). It suffices to check triangles with one vertex 0.
    m=max(map(sq,T))
    pairs=[(i,j,abs(det(u,v))) for i,u in enumerate(T) for j,v in enumerate(T[:i]) if det(u,v)]
    assert pairs
    for a,k in sorted((sq(v),k) for k,v in enumerate(G) if sq(v)<=m):
        v=G[k]
        for i,j,d in pairs:
            if abs(det(T[i],v))+abs(det(v,T[j]))<=d:return k,i,j
def no_orientation(T):
    # A positive dependence excludes EVERY homogeneous linear readout.
    for i,j,k in itertools.combinations(range(len(T)),3):
        a,b,c=T[i],T[j],T[k]
        u,v,w=det(b,c),det(c,a),det(a,b)
        if min(u,v,w)>0 or max(u,v,w)<0:
            assert all(u*a[t]+v*b[t]+w*c[t]==0 for t in both)
            return i,j,k
    raise AssertionError('no certificate')
def no_ellipse(T,G):
    # Necessary trace-normalized inequalities, relaxed to the *closed square*.
    def coeff(t):
        a,b=t;return a*a+b*b,a*a-b*b,2*a*b
    U=list(map(coeff,T));V=list(map(coeff,G))
    poly=[(F(x),F(y)) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    cuts=[]
    while poly:
        x,y=(sum(z)/len(poly) for z in zip(*poly))
        den=math.lcm(x.denominator,y.denominator)
        X=int(x*den);Y=int(y*den)
        def val(c):return c[0]*den+c[1]*X+c[2]*Y
        i=max(range(len(U)),key=lambda i:val(U[i]))
        k=min(range(len(V)),key=lambda k:val(V[k]))
        assert val(V[k])<val(U[i])
        cuts.append((i,k))
        a,b,c=[p-q for p,q in zip(V[k],U[i])]
        def f(t):return a+b*t[0]+c*t[1]
        Q=[]
        for p,q in zip(poly,poly[1:]+poly[:1]):
            l,r=f(p),f(q)
            if l>=0:Q.append(p)
            if l*r<0:Q.append(tuple(s+(t-s)*l/(l-r) for s,t in zip(p,q)))
        poly=Q
    return ' '.join(f'{i}/{k}' for i,k in cuts)
def no_line(T,G,swap):
    # Two charts (1,t) and (t,1), |t|<=1. Closed bad intervals cover each chart.
    L=[]
    for i in [max(range(len(T)),key=lambda i:abs(u[0]*T[i][1]-u[1]*T[i][0])) for u in [(0,1),(1,0),(1,1),(1,-1)]]:
        a,b=T[i][::1-2*swap]
        for k,r in enumerate(G):
            x,y=r[::1-2*swap]
            # |x+t*y|<=|a+t*b|. Include the two possible signs.
            for s in [-1,1]:
                lo=F(-1);hi=F(1)
                for c,d in [(a-s*x,b-s*y),(a+s*x,b+s*y)] if s==1 else [(-a-x,-b-y),(-a+x,-b+y)]:
                    if d>0:lo=max(lo,F(-c,d))
                    elif d<0:hi=min(hi,F(-c,d))
                    elif c<0:hi=F(-2)
                if hi>lo:L.append((lo,hi,i,k))
    L.sort()
    j=0;z=F(-1);n=0
    while z<1:
        u=z
        while j<len(L) and L[j][0]<=z:
            u=max(u,L[j][1]);j+=1
        assert u>z,(swap,z)
        n+=1;z=u
    return n
def q(v):
    x,y=v[:2]
    return (x-y)**2+(x-2*y)**2
def cheb(t,u,sign=1):return max(abs(t[0]-sign*u[0]),abs(t[1]-sign*u[1]))
def main():
    # A diagonal separator need not be optimal.
    assert q((3,2))<q((1,-1)) and sq((3,2))>sq((1,-1))
    assert inside([(1,0),(0,1)],[(1,0)]) is not None
    B=list(banks())
    assert [b[0] for b in B]==['smol_strong','smol_adam','pythia_strong']
    targets=B[0][2]+B[1][2];rivals=B[0][3]+B[1][3]
    assert len(targets)==64 and len(rivals)==16192
    assert (max(map(q,targets)),min(map(q,rivals)))==(124410250,172152202)
    C=[];E=[];F=[]
    for a,b in itertools.combinations(range(16),2):
        T=[(d[a],d[b]) for d in targets];G=[(d[a],d[b]) for d in rivals]
        witness=inside(T,G)
        row=dict(a=a,b=b,rival='',first='',second='',cone='',cuts='',chart0='',chart1='')
        if witness:row['rival'],row['first'],row['second']=witness
        else:
            row['cone']=' '.join(map(str,no_orientation(T)))
            if (a,b)!=(0,1):row['cuts']=no_ellipse(T,G)
            else:
                row['chart0']=no_line(T,G,0);row['chart1']=no_line(T,G,1)
        C.append(row)
    assert sum(v['rival']=='' for v in C)==3
    write('certificats',C)
    # Exact radius against simultaneous adversarial measurement errors on each endpoint.
    gap,i,j=min((cheb(t,u,-1),i,j) for i,t in enumerate(targets) for j,u in enumerate(targets))
    assert gap==120
    print([x for x in C if x['cone']],gap,i,j,targets[i][:2],targets[j][:2])
    for n,unit,A,H in B:
        ratio=unit//2**19
        maxT=max(map(q,A));minG=min(map(q,H))
        count=lambda g:sum(q(v)<145000000*ratio**2 for v in g)
        E.append(dict(bank=n,unit=unit,kept=count(A),false=count(H),max_target=maxT,min_other=minG))
        if ratio==1:
            # Even 30 units per reading do not compromise detection.
            # q is convex. Max occurs at corners, min bounded by two independent differences.
            assert max(q((x+u,y+v)) for x,y,*_ in A for u,v in itertools.product([-60,60],repeat=2))<145000000
            assert min(max(0,abs(x-y)-120)**2+max(0,abs(x-2*y)-180)**2 for x,y,*_ in H)>145000000
            for k,t in enumerate(A):
                def loss(s):return min(cheb(t,u,s) for u in targets)
                rivals=[u for u in targets if u is not t]
                assert loss(1)==0 and loss(-1)>=120
                same=min(cheb(t,u) for u in rivals)
                F.append(dict(bank=n,k=k,x=t[0],y=t[1],Q=q(t),opposite=loss(-1),omitted=same,
                              leave_one=int(same<loss(-1)),tie=int(same==loss(-1))))
    write('ellipse',E);write('direction',F)
    print(E,sum(z['leave_one'] for z in F))
if __name__=='__main__':main()
