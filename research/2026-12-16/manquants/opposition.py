"""C212. The weak pair in two or three regimes. Integer witnesses."""
from base212 import *
from scipy.optimize import linprog
from math import gcd
# Primitive elimination from C199, degre.py.
def primitive(v):
    a=gcd(*v)
    return [int(x//a) for x in v] if a else v
def annihilate(A):
    # Unknown positive masses w, one per selected inequality. Primitive integer row operations.
    H=[primitive(list(map(int,v))) for v in A if any(v)]
    n=len(H[0]);tops=[];pivot=[]
    for j in range(n):
        pos=min((k for k,r in enumerate(H) if r[j]),key=lambda k:(abs(H[k][j]).bit_length(),k),default=None)
        if pos is None:continue
        row=H.pop(pos);a=row[j]
        tops.append(row);pivot.append(j)
        for k,r in enumerate(H):
            if r[j]:
                b=r[j];g=gcd(a,b)
                H[k]=primitive([u*(a//g)-v*(b//g) for u,v in zip(r,row)])
    if len(pivot)!=n-1:return
    free=next(j for j in range(n) if j not in pivot)
    z=[0]*n;z[free]=1
    for j,r in reversed(list(zip(pivot,tops))):
        q=sum(u*v for u,v in zip(z,r))
        z=[v*r[j] for v in z];z[j]=-q;z=primitive(z)
    if z[free]<0:z=[-v for v in z]
    if min(z)>0:return z


def solve(A):
    B=np.array(A,dtype=float);B/=np.maximum(np.max(abs(B),axis=0),1e-12)
    z=linprog(np.zeros(B.shape[1]),A_ub=-B,b_ub=-np.ones(len(B)),bounds=(None,None),method='highs-ds')
    if z.success:
        w=z.x/np.maximum(np.max(abs(np.array(A,dtype=float)),axis=0),1e-12)
        for k in (45,60,80,100):
            v=[round(a*(2**k)) for a in w]
            if min(np.array(A,dtype=object)@v)>0:return 'success',[],v
    for seed in range(10):
        q=linprog(np.random.default_rng(212+seed).random(len(B)),A_eq=np.vstack([B.T,np.ones(len(B))]),
                  b_eq=np.r_[np.zeros(B.shape[1]),1.],bounds=(0,None),method='highs-ds')
        if q.success:
            h=np.flatnonzero(q.x>1e-10)
            v=annihilate(np.array(A,dtype=object)[h].T)
            if v and not any(np.array(A,dtype=object)[h].T@v):return 'collision',h,v
    raise AssertionError('no certificate')
def examples(sets,a,b):
    # First sign positive, second negative vs the reverse.
    z=[i for i in I if Q[i,a]>0>Q[i,b]]
    mask=(1<<a)|(1<<b)
    G=[];T=[]
    for i in z:
        for u,v in itertools.product(sets,repeat=2):
            G.append([F(x)-F(y) for x,y in zip(banks()[u]['A'][i],banks()[v]['A'][i^mask])])
            T.append((int(i),u,v))
    L=max(x.denominator for row in G for x in row)
    return [[int(x*L) for x in row] for row in G],T
def main():
    assert solve([[1],[-1]])[0]=='collision' and solve([[1],[2]])[0]=='success'
    H=[]
    for models in ['0','1','2','01','02','12','012']:
        for a,b in itertools.combinations(range(7),2):
            Z,T=examples(list(map(int,models)),a,b)
            mode,h,w=solve(Z)
            H.append(dict(models='m'+models,a=a,b=b,result=mode,n=len(h),support=' '.join('.'.join(map(str,T[i])) for i in h),values=' '.join(map(str,w))))
        print(models,[(r['a'],r['b'],r['n']) for r in H if r['models']=='m'+models and r['result']=='collision'],flush=True)
    emit('opposition',H)
if __name__=='__main__':main()
