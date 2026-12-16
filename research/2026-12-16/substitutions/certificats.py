"""Integer audit of the main claims. Standard library, no optimization solver."""
from tables import build as equations, lower, check, Q
from concave import verify as refute
from robuste import verify as dual_game
from polygone import data, errors, source, study, minimal, safety, area
from inclusions import *
def key(r):
    return r['pair'],r['test'],r['mode']
def audits():
    V=defaultdict(dict);W=defaultdict(dict);Y=defaultdict(dict)
    for r in read('valeurs'):V[key(r)][int(r['net']),int(r['raw'])]=int(r['value'])
    for r in read('valeurs_exactes'):W[r['pair'],r['mode']][int(r['net']),int(r['raw'])]=int(r['value'])
    for r in read('temoins'):Y[key(r)][int(r['row'])]=int(r['weight'])
    for r in read('bornes'):
        t,z,m=key(r);E,u=equations(t,z,m)
        k=lower(E,u,[Y[key(r)].get(j,0) for j in range(len(E))])
        assert k==Q(int(r['numerator']),int(r['denominator']))
        hi=check(E,u,V[key(r)])
        assert k<=hi<k+Q(1,100000) and fmt(hi)==r['upper']
        if z=='all':
            assert check(E,u,W[t,m])==k
            a=[s for s in read('exact') if s['pair']==t and s['mode']==m][0]
            assert k==Q(int(a['num']),int(a['den']))
            # Reconstruct the fourth corner independently on each of the 448 rows.
            if t=='joint':
                def at(j,x):
                    return W[t,m][j,x] if m=='free' else sg(x)*W[t,m][j,abs(x)]
                for i,(l,r) in enumerate(zip(matrix(T[0]),matrix(T[1]))):
                    a,b,c,d,e,f,g=[at(j,x) for j,x in enumerate(l[:3]+r)]
                    assert a+d==b+c and d+g==e+f
    assert len(V)==42 and len(W)==6
    for name in ['dual','concave']:
        D=defaultdict(dict)
        for r in read(name):D[r['pair'],r['test'],int(r['cards'])][int(r['row'])]=int(r['weight'])
        for (t,test,n),v in D.items():
            E,z=equations(t,test,'concave',range(n));lo,hi=refute(E,z,[v.get(i,0) for i in range(len(E))])
            assert lo>=0 and hi>0
        if name=='dual':assert len(D)==11
    print('42 rational bounds, six exact minima and concavity contradictions checked')
def deletions():
    def ok(z,info):return all(z[k]==v for k,v in info.items())
    A=read('retraits');B=read('conflits');C=read('echelles')
    n=0
    for info,U,tt in sample():
        r,=[z for z in A if ok(z,info)]
        m=int(r['keep']);D=build(U,tt);N=int(r['n']);F=[]
        for row in B:
            if not ok(row,info):continue
            u=int(row['mask']);g=D[int(row['code']),int(row['false_position'])]
            if row['kind']=='cycle':
                L,ids,cols=contrasts(g,tt,u);y=list(map(int,row['weights'].split()))
                q=[dot(x,y) for x in zip(*L)]
                assert min(q)>=0 and max(q)>0
            else:assert basic(g,tt)[u]==row['kind']
            F.append(u)
        assert all(m&b!=b for b in F)
        # Exclude every strictly larger subset, including all alternative card deletions.
        for j in range(1<<N):
            if j.bit_count()>m.bit_count():assert any(j&b==b for b in F)
        assert N-m.bit_count()==int(r['drop'])
        for (j,h),d in D.items():
            row,=[z for z in C if ok(z,info) and int(z['code'])==j and int(z['false_position'])==h]
            w=list(map(int,row['steps'].split()));L,ids,cols=contrasts(d,tt,m)
            assert len(cols)==len(w) and min(w)>0 and all(dot(x,w)==0 for x in L)
        n+=1
    assert n==72
    print('72 exact card deletion optima checked')
def unpack(s):return tuple(map(int,s.split('/')))
def keys(s):
    return tuple((a,int(b)) for a,b in (v.split('_') for v in s.split()))
def games():
    D=data(T[0])|data(T[1])
    p,s=study(D);assert len(s)==len(p)==3 and minimal(p,D)==(309,337,279)
    assert not errors((309,337,279),D)
    assert len(errors((1,1,1),D))==3
    assert not errors((309,337,279),data(T[0],reload=True)|data(T[1],reload=True))
    for name in ('joint',)+T+('self','others'):
        d=D if name=='joint' else (data(name) if name in T else {k:v for k,v in D.items() if (role(k[1])=='self')==(name=='self')})
        A={}
        for r in read('arbres'):
            if r['pair']!=name:continue
            ex=keys(r['excluded']);w=unpack(r['coefficients']);z=keys(r['active']);y=unpack(r['dual'])
            t=dual_game({k:v for k,v in d.items() if k not in ex},w,z,y)
            assert t==Q(int(r['num']),int(r['den']))
            A[ex]=t,z
        def explore(ex,k):
            p,z=A[ex]
            if not k:return p
            return max([p]+[explore(tuple(sorted(ex+(a,))),k-1) for a in z])
        for r in read('robuste'):
            if r['pair']!=name or not r['rule'].startswith('budget'):continue
            b=int(r['rule'][-1]);p=explore((),b);w=unpack(r['coefficients'])
            assert p==sorted(Q(dot(v,w),S*sum(w)) for v in d.values())[b]
            assert fmt(p)==r['safety']
    print('Closed simplexes and all robust game branches checked')
def witness():
    for t,i in zip(T,[135,138]):
        a,b,c,d=matrix(t)[i]
        assert (b-a)*(d-c)<0 or (c-a)*(d-b)<0
    for z in read('marges'):
        q=matrix(z['pair'])[int(z['i'])]
        assert list(q)==[int(z[k]) for k in K]
    for r in read('prevoir'):
        if r['model']=='linear' and r['box']=='all':assert int(r['errors'])==(1 if r['pair']==T[0] else 0)
    for r in read('dominance'):
        if r['model']=='qwen' and r['test']=='self-both':assert int(r['left'])==(46 if r['sample']=='fr' else 16)
    assert sum(int(r['tested']) for r in read('recherche'))==31776
    assert sum(int(r['eligible']) for r in read('recherche'))==24510
    print('Raw margins, signs and search denominators checked')
if __name__=='__main__':
    assert __debug__
    witness();games();deletions();audits()
