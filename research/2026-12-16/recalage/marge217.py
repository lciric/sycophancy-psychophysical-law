"""C217. Certify the same geometry after arbitrary simultaneous entry errors and re-fitting."""
from base217 import *
from etoile import compatible,neighbours,finish
from extension import verify_star
def main():
    H=[]
    R=group(read('retraits'),'face')
    V={int(r['face']):r for r in read('etoile')+read('extension')}
    for t,k,X,Z,y,r,M,P,p,q in cases():
        if t==1:break
        assert p>0
        # Original minimum inter-row distance, rounded strictly down if necessary.
        g=math.isqrt(min(ip(M,i,j,i,j) for i,j in pairs(64)))
        assert g>0
        f=10**14
        a=math.isqrt((p*f*f)//q)
        assert a*a*q<=p*f*f<(a+1)**2*q
        root=int(V[k]['root']);N=list(parse(V[k]['neighbors']))
        for den in [10**6,10**5]:
            eps=F(scale,den)
            lower=F(a,f)-64*eps/g
            assert lower>0 and 8*eps<g
            ok=compatible(X,M,r+2*eps,lower.numerator**2,lower.denominator**2)
            if (str(k),) in R:
                try:
                    v=verify_star(R[str(k),],ok)
                except AssertionError:v=None
                star=v==(root,N)
            else:star=neighbours(root,ok)==sorted(N)
            n=0;good=0
            if star:
                A,n,cut=finish(root,N,ok,budget=15000)
                good=int(not cut and len(A)==1)
                if good:
                    u=A[0]
                    assert all((i^j).bit_count()==sum(a!=b for a,b in zip(Z[u[i]],Z[u[j]])) for i,j in pairs(64))
            H.append(dict(model=t,face=k,den=den,separation=rnd(g/scale),cosfloor=rnd(lower),star=int(star),nodes=n,guarantee=good))
        print(k,H[-2]['guarantee'],H[-1]['guarantee'],flush=True)
    emit('marge217',H)
if __name__=='__main__':main()
