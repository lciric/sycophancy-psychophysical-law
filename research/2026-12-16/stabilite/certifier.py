"""C221 · exact constants and rational sign tests. Python 3.10+ standard library."""
from fractions import Fraction as F
import hashlib, itertools, json, runpy, tempfile
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO

D = Path(__file__).resolve().parent
R = D.parent/'rotation'
src = (R/'lineaire.py').read_bytes()
assert (hashlib.sha256(src).hexdigest()+'  lineaire.py') in (R/'SHA256SUMS').read_text('utf8').splitlines()
# Run the known false winner first, outside the sealed directory.
with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
    tmpfile = Path(tmp)/'lineaire.py'
    tmpfile.write_bytes(src)
    lib = runpy.run_path(str(tmpfile))
    assert json.loads((Path(tmp)/'linear.json').read_text('utf8')) == json.loads((R/'linear.json').read_text('utf8'))
assert lib['p'] and not lib['q'] and lib['r']
M = lib['M']
Z = [[-1,-1,-1],[1,1,-1],[-1,-1,1]]
tr = sum(x*x for row in M for x in row)
assert tr == 76

def sector(name,h,us,limit,expect=True):
    # h is the selected upper bound on eta*L
    a = h/2
    q = 1-a
    c,v = 1+q,a*a
    path = [(c,v)]
    for u in us:
        # match the coefficients of N=||w||^2, T=<w,b>, B=||b||^2
        # of the Cauchy majorant, before substituting N <= v B
        lam = a*a/(q*q*u)
        p = [(1+lam)*(q*q+a*a/lam),
             2*(1+lam)*(-u*q*q+a*a/lam),
             (1+lam)*(q*q*u*u+a*a/lam)]
        factor = (q*q+a*a/u)*(1+u)
        assert p == [factor,0,factor*u] and all(x>=0 for x in p)
        c,v = 1+q*(1+u)*c, factor*(v+u*c*c)
        path.append((c,v))
    ok = v < limit*c*c
    assert ok == expect
    return dict(name=name,h=h,us=us,centres_and_squared_radii=path,steps=len(us)+2,
                ratio=v/c**2,threshold=limit,certified=ok,slack=limit*c*c-v)

t = F(3,4)
rows = [
  sector('loose',F(1),[F(1,3),F(1,2)],t),
  sector('triple',F(8,7),[F(1,4),F(4,3)],t),
  sector('four',F(9,10),[F(1,6),F(1,2)],F(1,2)),
  sector('seven_cube',F(49,100),[F(1,24),F(1,10)],F(1,7)),
  sector('nonlinear_example',F(2,5),[F(1,36),F(1,18)],F(1,7)),
  sector('five_steps_no_certificate',F(1),[F(1,6),F(3,8),F(11,8)],t,False),
  sector('five_steps_small',F(24,25),[F(3,20),F(1,3),F(6,5)],t),
]
assert rows[0]['centres_and_squared_radii'][-1] == (F(5,2),F(15,4))
c,v = rows[1]['centres_and_squared_radii'][-1]
# A rational lower bound on c/2 - sqrt(v/3)
eps = F(1,400)
assert c/2>eps and (c/2-eps)**2>v/3
cc,vv = rows[3]['centres_and_squared_radii'][-1]
assert cc>F(111,100) and (cc-F(1,50))**2>7*vv

cn,vn=rows[4]['centres_and_squared_radii'][-1]
assert cn>F(58,100) and (cn-F(58,100))**2>7*vn
assert F(45,800)**2*7 < F(15,100)**2

def diff2(l,r):
    return sum((x-y)**2 for x,y in zip(l,r))
B = [[sum(F(z*m,6) for m,z in zip(col,row)) for col in zip(*M)] for row in Z]
def compare(den):
    X = [[(F(0),F(0))]*3 for _ in Z]
    K = [[F(sum(x*y for x,y in zip(u,w)),den) for w in M] for u in M]
    arm = []
    for k in range(4):
        X = [lib['step'](s,m,K) for s,m in zip(Z,X)]
        gains = {}
        for perm in itertools.permutations(range(3)):
            if perm == (0,1,2): continue
            g = lib['plus'](*(lib['mult'](Z[p][j]-Z[i][j],X[i][j]) for i,p in enumerate(perm) for j in range(3)))
            assert g[1]-g[0]<F(1,10**18)
            D2 = sum(diff2(B[i],B[p]) for i,p in enumerate(perm))
            if k == 3 and F(tr,2*den) <= F(8,7):
                # sum of signed margins is 6 times the parameter score
                assert g[1] < -6*F(6,den)*eps*D2
            gains[''.join(map(str,perm))] = dict(low=g[0],high=g[1],squared_distance=D2)
        arm.append(gains)
    return dict(den=den,h_upper=F(tr,2*den),times=arm)
arms = [compare(i) for i in [13,19,34]]
assert arms[0]['times'][-1]['120']['low']>0
assert all(a['times'][-1]['120']['high']<0 for a in arms[1:])
# Coercivity for the whole shifted sign cube from elementary pair distances.
cube = list(itertools.product([-1,1],repeat=7))
assert len(cube)==128 and max(sum(x*x for x in l) for l in cube)==7
assert min(diff2(l,r) for l,r in itertools.combinations(cube,2)) == 4
# eta L = 2 gives a tie after four steps even in one dimension.
y=0
for _ in range(4): y=y-2*(y-1)
assert y==0
result=dict(bounds=rows,examples=arms,eta_L_2_endpoint=y)
(D/'bornes.json').write_bytes((json.dumps(result,indent=2,default=str)+'\n').encode())
for r in rows: print(r['name'],r['ratio'],r['threshold'],r['certified'])
for arm in arms:print(arm['den'], {p:round(float(g['high']),7) for p,g in arm['times'][-1].items()})
