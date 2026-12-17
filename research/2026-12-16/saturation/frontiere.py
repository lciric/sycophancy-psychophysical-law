"""C207. Exact terminal interval for every positive scale above a boundary and every odd concave link."""
from roles import raw
from depart import *
def cap(z,t):
    return sum(max(-t,min(t,a)) for a in z)
def boundary(x,y):
    # Late English. Oriented errors. Compare sum clip(k*y,s) minus sum clip(x,s).
    den=max(float(t).as_integer_ratio()[1] for t in itertools.chain(x,y))
    X=list(map(int,x*den));Y=list(map(int,y*den))
    A=sorted(set(map(abs,X)));B=sorted(set(map(abs,Y)))
    assert min(A+B)>0 and sum(Y)>0 and sum(X)>0
    cx={a:cap(X,a) for a in A};cy={b:cap(Y,b) for b in B}
    assert min(cy.values())>=0
    # At (s=a,k=a/b), D=(a*Cy(b)-b*Cx(a))/b.
    def last(knots,tail):
        # Each knot is (k numerator, positive denominator, D numerator with same denominator).
        # Find the rightmost zero bounding an interval of strict negativity.
        for j in range(len(knots)-1,-1,-1):
            u,v,d=knots[j]
            if d>=0:continue
            if j+1==len(knots):
                assert tail>0
                return Q(u*tail-d,v*tail)
            p,q,e=knots[j+1];assert e>=0
            return Q(u*e-p*d,v*e-q*d)
        return Q(0)
    # On a horizontal line s=a, slope is zero after last knot.
    # On a ray s=k*b, terminal slope is Cy(b).
    results=[]
    for a in A:
        kn=[(0,1,-cx[a])]+[(a,b,a*cy[b]-b*cx[a]) for b in reversed(B)]
        results.append((last(kn,0),'fixed',a))
    for b in B:
        kn=[(0,1,0)]+[(a,b,a*cy[b]-b*cx[a]) for a in A]
        results.append((last(kn,cy[b]),'ray',b))
    maximal,source,knot=max(results);linear=Q(sum(X),sum(Y))
    assert maximal>=linear
    u,v=maximal.numerator,maximal.denominator
    Z=[a*u for a in Y];W=[a*v for a in X]
    S=set(map(abs,Z+W))
    dif=[cap(Z,t)-cap(W,t) for t in S]
    assert min(dif)==0 and max(dif)>0
    return dict(boundary=str(maximal),ratio=fmt(maximal),linear=str(linear),slope=fmt(linear),factor=fmt(1/maximal),
       kind=source,knot=knot,scale=den,tight=dif.count(0))
def main():
    R,_,_=raw();T=[]
    for j in range(13):
        keep=np.arange(48)//4!=j
        z=[R[k][0]['en-en-late-self'][keep] for k in ('rlvr','qwen')]
        T.append(dict(omit=j if j<12 else 'all_kept',**boundary(*z)))
    save('frontiere',T)
    print(T[-1],max(t['ratio'] for t in T))
if __name__=='__main__':main()
