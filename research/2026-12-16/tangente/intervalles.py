"""C222. Enclose all 4-step perturbed paths by directed rational rounding, independent of intermediates."""
from pathlib import Path
import math,json,gzip,hashlib
from fractions import Fraction as F
D=Path(__file__).resolve().parent
def read(directory,filename):
    folder=D.parent/directory
    b=(folder/filename).read_bytes()
    assert hashlib.sha256(b).hexdigest()+'  '+filename in (folder/'SHA256SUMS').read_text('utf8').splitlines()
    return json.loads(gzip.decompress(b) if filename.endswith('.gz') else b,parse_float=F)
K=read('stabilite','pas.json')['K']
t,=[v for v in read('prospectif','mesures/new-pythia.json.gz')['cases'] if v['n']==7 and v['mode']=='strong']
P={sum(1<<j for j,(s,y) in enumerate(zip(t['train'],p['sign'])) if ('vote: A.' in s)==(y==1)):p for p in t['paths']}
I=[48,52,120];J=range(7)
Z=[P[i]['sign'] for i in I]
def diff(a,b):return [x-y for x,y in zip(a,b,strict=True)]
def norm(a):return max(map(abs,a))
def dot(a,b):return sum(u*v for u,v in zip(a,b,strict=True))
C=[diff(z2,z1) for z1,z2 in zip(Z,Z[1:]+Z[:1])]
Y=[diff(P[i]['train']['m'],t['initial']) for i in I]
goal=sum(dot(y,c) for y,c in zip(Y,C))
assert all(0<u<2 for row in K for u in row)
assert all(K[i][j]==K[j][i] for i in J for j in J)
def check_pd(A):
    for k in J:
        assert A[k][k]>0
        for i in range(k+1,7):
            for j in range(k+1,7):A[i][j]-=A[i][k]*A[k][j]/A[k][k]
check_pd([a[:] for a in K])
check_pd([[(F(1342,1000) if i==j else 0)-K[i][j] for j in J] for i in J])
# Integer intervals enclose tanh(x/2) for grid input x. All denominators use S.
S=10**15
assert 2*S<math.factorial(21)
def ceil(a,b):return -((-a)//b)
def tanh_bounds(x):
    if x<0:
        l,h=tanh_bounds(-x);return -h,-l
    assert isinstance(x,int) and x<=64*S
    a=b=l=h=S
    for j in range(1,21):
        a=a*x//(S*64*j);b=ceil(b*x,S*64*j)
        l+=a;h+=b
    h+=1  # tail < 2/21! when q=x/(64*S)<=1
    for _ in range(6):l=l*l//S;h=ceil(h*h,S)
    return (l-S)*S//(l+S),ceil((h-S)*S,h+S)
# Scale K exactly. Decimal fractions were read without a binary floating point conversion.
A=math.lcm(*(x.denominator for row in K for x in row))
B=[[int(x*A) for x in row] for row in K]
def image(z,lo,hi,r=0):
    a=[tanh_bounds(x) for x in lo];b=[tanh_bounds(x) for x in hi]
    # Each coordinate increases with its own input, decreases with all other inputs.
    left=[lo[j]-r+sum(B[j][k]*(S*z[k]-(a if j==k else b)[k][1]) for k in J)//A for j in J]
    right=[hi[j]+r+ceil(sum(B[j][k]*(S*z[k]-(b if j==k else a)[k][0]) for k in J),A) for j in J]
    assert all(x<=y for x,y in zip(left,right))
    return left,right
def test(r):
    total=0;bad=[];pieces=[]
    for y,c,z in zip(Y,C,Z):
        l=u=[0]*7
        for _ in range(4):l,u=image(z,l,u,r)
        total+=sum(max(a*p,b*p) for a,b,p in zip(l,u,c))
        bad.append([j for j in J if not l[j]<=y[j]*S<=u[j]])
        pieces.append([l,u])
    return dict(radius=r,upper=total,excludes=[I[i] for i,v in enumerate(bad) if v],outside=bad,boxes=pieces)
def boundary(check):
    l=0;h=10000
    assert check(test(0)) and not check(test(S))
    while h>l+1:
        m=(h+l)//2
        if check(test(m*(S//10000))):l=m
        else:h=m
    return test(l*(S//10000))
bounds={'one_hundredth':test(S//100),'five_hundredths':test(S//20),
        'any_win':boundary(lambda p:p['upper']<0),
        'full_gain':boundary(lambda p:p['upper']<goal*S),
        'output_vector':boundary(lambda p:bool(p['excludes']))}
for key,val in bounds.items():print(key,val['radius']/S,val['upper']/S,val['excludes'])
# Construct paths, always ending at the observed vector except for the approximate inverse check.
def witness(y,z):
    def f(x):return [dot(row,[s-math.tanh(float(a)/2) for a,s in zip(x,z)]) for row in K]
    x=list(map(float,y))
    for _ in range(160):x=diff(list(map(float,y)),f(x))
    x=[round(a*S) for a in x]
    lo,hi=image(z,x,x)
    e=max(norm(diff([F(a,S) for a in v],y)) for v in [lo,hi])
    assert e<F(1,10**11)
    # Exact inverse exists by the contraction proof. Distance to the grid point < 9e.
    ref=[[0]*7]
    for _ in range(4):
        l,h=image(z,ref[-1],ref[-1])
        ref.append([(u+v)//2 for u,v in zip(l,h)])
    def gap(path):
        result=[]
        for a,b in zip(path[:-1],path[1:]):
            l,h=image(z,a,a)
            result.append(max(norm(diff(v,b)) for v in [l,h]))
        return result
    delta=diff([a*S for a in y],ref[4])
    mixed=[[v+round(d*j/4) for v,d in zip(row,delta)] for j,row in enumerate(ref[:4])]+[[a*S for a in y]]
    last=ref[:4]+[[a*S for a in y]]
    before=ref[:3]+[x]
    assert mixed[0]==[0]*7 and last[0]==[0]*7
    return dict(all_steps=[math.ceil(u) for u in gap(mixed)],last=[math.ceil(u) for u in gap(last)],
                inverse=x,inverse_residual=str(e),early=[math.ceil(u) for u in gap(before)[:-1]]+
                [math.ceil(gap(before)[-1]+9*e*S),0],base=ref,mixed=mixed[:4])
paths=[witness(y,z) for y,z in zip(Y,Z)]
caps={k:max(max(u[k]) for u in paths) for k in ['all_steps','last','early']}
print('sufficient', {k:v/S for k,v in caps.items()})
assert min(caps.values())>bounds['output_vector']['radius']
out=dict(scale=S,goal=str(goal),bounds=bounds,witnesses=paths,sufficient=caps)
(D/'bornes.json').write_bytes((json.dumps(out,indent=2)+'\n').encode())
