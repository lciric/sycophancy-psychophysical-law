"""Search for cycles with a fixed global grouping. Minimize the number n only where a proof is given."""
from triangles import *
from scipy.optimize import milp,LinearConstraint,Bounds
def weight(n,p,i,j):
    q=restrict(p,i,j)
    m=len(q)
    v=[0]*(2**n)
    for k in range(m+1):
        for u in choose(q,k):
            w=Q(1,(m+1)*math.comb(m,k));a=sum(u)
            v[a+2**i]=w;v[a+2**j]=-w
    return v
def rows(n,p):
    return [weight(n,p,*ij) for ij in ((0,1),(1,2),(2,0))]
def orientations(y,D):return [sum(a*b for a,b in zip(y,w)) for w in D]
def certify(y,n,p,mono):
    if mono:
        assert all(y[j]<=y[j|1<<i] for j in range(2**n) for i in range(n))
    w=orientations(y,rows(n,p))
    assert min(w)>0
    return w
def samples(n):
    seen=set()
    for p in partitions(list(range(n))):
        # Uncompared examples may be relabelled; enumerate one canonical partition for each type.
        z=tuple(sorted((b&7,b.bit_count()) for b in p))
        if z in seen:continue
        seen.add(z)
        yield p
def find(n,mono):
    A=[];d=2**n
    if mono:
        for i in range(n):
            for j in range(d):
                if j>>i&1:continue
                t=np.zeros(d);t[j]=-1;t[j|1<<i]=1
                A.append(t)
    for p in samples(n):
        D=rows(n,p)
        if not any(map(sum,zip(*D))):continue
        scale=math.lcm(*(v.denominator for w in D for v in w))
        Q0=np.array([[int(v*scale) for v in w] for w in D]+A,dtype=float)
        r=milp(np.ones(d),integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(Q0,[1]*3+[0]*len(A),np.inf))
        if r.success:
            y=np.rint(r.x).astype(int).tolist()
            return p,y,certify(y,n,p,mono)
def main():
    H=[]
    for mono in (False,True):
        for n in range(5,8):
            z=find(n,mono)
            if not z:
                print(n,mono,'not found')
                continue
            p,y,w=z
            print(n,mono,p,[j for j,t in enumerate(y) if t],w)
            H.append(dict(n=n,monotone=int(mono),groups=label(p),table=code(y),edges=' '.join(map(str,w))))
            break
    write('petits',H)
if __name__=='__main__':main()
