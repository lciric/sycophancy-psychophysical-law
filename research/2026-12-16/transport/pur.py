"""C211. Verify the optimum over the reals without an SVD or an assignment solver."""
from registre import *
U=2**19
C=2**26
T=2**76
def tr(A):return list(zip(*A))
def dot(A,B):return [[sum(x*y for x,y in zip(r,c)) for c in tr(B)] for r in A]
def root(z):
    a=math.isqrt(z)
    return a+int(a*a<z)
def nrm(A):return root(sum(a*a for r in A for a in r))
def spd(A):
    # Fraction-free elimination. Positive leading minors are necessary and sufficient.
    A=[list(v) for v in A];n=len(A);den=1
    for j in range(n):
        p=A[j][j]
        assert p>0
        for i in range(j+1,n):
            for k in range(j+1,n):
                z=p*A[i][k]-A[i][j]*A[j][k]
                assert z%den==0
                A[i][k]=z//den
        den=p
def reference(X):
    n=len(X);m=len(X[0]);assert n==128 and T%(2*U*n)==0
    Z=[[(n*v-sum(col))*(T//(U*n)) for v,col in zip(r,tr(X))] for r in X]
    d=1<<max(0,(nrm(Z)//T).bit_length())
    P=[[v//d for v in row] for row in Z]
    for k in range(60):
        G=dot(tr(P),P)
        defect=nrm([[G[i][j]-int(i==j)*T*T for j in range(m)] for i in range(m)])
        if defect<10000*T:break
        W=dot(P,G)
        P=[[(3*T*T*x-y+T*T)//(2*T*T) for x,y in zip(a,b)] for a,b in zip(P,W)]
    assert defect<10000*T
    M=dot(tr(P),Z);H=[[M[i][j]+M[j][i] for j in range(m)] for i in range(m)]
    # H has denominator 2T^2. The lower bound is checked, never inferred from convergence.
    mu=F(1,100000)
    spd([[100000*H[i][j]-int(i==j)*2*T*T for j in range(m)] for i in range(m)])
    R=dot(P,H)
    residual=nrm([[2*T*T*a-b for a,b in zip(u,v)] for u,v in zip(Z,R)])
    eta=F(defect,T*T)
    upper=eta+2*(F(residual,2*T**3)+eta*F(nrm(H),2*T*T))/mu
    assert upper<F(1,10**10)
    return P,upper,k
def scaled(X):
    A=[[int(U*v) for v in row] for row in X]
    assert all(a/U==v for r,t in zip(A,X) for a,v in zip(r,t))
    return A
def main():
    H=[]
    for z in read('rayons'):
        s=int(z['s']);t=int(z['t']);train=z['task']=='train'
        matchrow=lambda d:all(d[k]==z[k] for k in ['task','s','t','panel'])
        A=[list(map(int,d['values'].split())) for d in read('tables') if matchrow(d)]
        potentials=[int(d['potential']) for d in read('potentiels') if matchrow(d)]
        r=F(z['integer_radius']);cycle=list(map(int,z['cycle'].split()))
        assert r>0 and F(z['radius'])==r/U and len(A)==len(potentials)==128
        if train:
            B=scaled(banks()[s]['B']);scale=1;delta=F(0);iterations=0;upper=F(0)
            assert A==[[y*(1 if i>>j&1 else -1) for j,y in enumerate(banks()[s]['bits'])] for i in range(128)]
        else:
            features=list(range(16))
            if z['panel']=='first_win':
                row=next(d for d in read('choix') if d['selection']=='first_win' and int(d['side'])==s)
                features=list(map(int,row['questions'].split()))
            assert z['panel'] in ('first_win','all')
            X,B=[scaled([[v[k] for k in features] for v in banks()[b]['A']]) for b in [s,t]]
            P,upper,iterations=reference(X)
            # Verify the exact polar rounds to the stored lookup at the advertised precision.
            err=F(max(abs(a*(T//C)-p) for row,v in zip(A,P) for a,p in zip(row,v)),T)
            delta=err+upper
            assert delta*2*C<1
            scale=C
        m=len(B[0]);radius=r/U;low=radius;G=L=0;errnum=0
        successors=dict(zip(cycle,cycle[1:]+cycle[:1]))
        # Round the perturbation bound upwards before comparing all directed edges.
        h=2**48
        error=F((delta.numerator*h+delta.denominator-1)//delta.denominator,h)*scale*2
        e,f=error.numerator,error.denominator
        for i,(a,b) in enumerate(zip(A,B)):
            assert len(a)==len(b)==m
            length=sum(map(abs,b));small=None
            for j,u in enumerate(A):
                if i==j:continue
                dif=[v-w for v,w in zip(a,u)];n=sum(map(abs,dif));g=sum(v*w for v,w in zip(dif,b))
                assert n>0 and g*r.denominator-n*r.numerator>=potentials[j]-potentials[i]
                if successors.get(i)==j:G+=g;L+=n;errnum+=length
                small=n if small is None else min(n,small)
            low=min(low,(r*small-error*length)/(U*(small+error*m)))
        assert G==r*L and L>error*m*len(cycle)
        high=(G+error*errnum)/(U*(L-error*m*len(cycle)))
        print(s,t,z['panel'],iterations,float(low),float(high),flush=True)
        assert 0<low<=radius<=high
        H.append(dict(task=z['task'],s=s,t=t,panel=z['panel'],steps=iterations,
                   bound='%.4g'%float(upper),low=str(low),high=str(high),
                   lower_num=math.floor(low*10**10)/10**10,upper_num=math.ceil(high*10**10)/10**10))
    write('reels',H)
if __name__=='__main__':main()
