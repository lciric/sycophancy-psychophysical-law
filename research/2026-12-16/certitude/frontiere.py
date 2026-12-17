"""C216. A sharp deterministic separation using second differences of a signed cube."""
from base216 import *
def majority(x):return 1 if sum(x)>0 else -1
def example():
    # Negative control: replacing just one sign by a majority is not a bijection.
    C=list(itertools.product([-1,1],repeat=3))
    assert len({(majority(p),*p[1:]) for p in C})<8
    V=[(1,1,1),(1,1,-1),(1,-1,1)]
    Z=[tuple(majority([a*b for a,b in zip(v,p)]) for v in V) for p in C]
    assert set(C)==set(Z)
    assert any(ham(C[i],C[j])!=ham(Z[i],Z[j]) for i,j in pairs(8))
    R=[]
    for p,z in zip(C,Z):
        b=tuple(dot(v,p) for v in V)
        # 4Y = 2Z + B where B/2 is a linear function of C
        y=[2*x+q for x,q in zip(z,b)]
        assert all(abs(q-4*u)==abs(q-2*v)==1 for q,u,v in zip(y,z,b))
        R.append(dict(c=string(p),z=string(z),linear_twice=string(b),observed_times_four=string(y)))
    emit('frontiere',R)
def check():
    C=list(itertools.product([-1,1],repeat=3))
    N=Counter()
    for f in itertools.product([-1,1],repeat=8):
        if sum(f):continue
        sq=max(abs(f[i]-f[i^a]-f[i^b]+f[i^a^b]) for i in range(8) for a,b in itertools.combinations([1,2,4],2))
        lit=any(all(f[i]==v*row[k] for i,row in enumerate(C)) for k in range(3) for v in [-1,1])
        assert (sq==0)==lit
        N[sq]+=1
    assert sum(N.values())==70 and N[0]==6
    emit('carres',[dict(delta=k,balanced=N[k]) for k in sorted(N)])
if __name__=='__main__':example();check()
