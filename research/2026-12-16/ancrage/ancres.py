"""C214. Sharp envelope with unrestricted monotone maps between fixed A-B controls."""
from calibre import *
def events(C):
    d=defaultdict(list)
    for (x,y),v in C:
        d[x].append(v);d[y].append(tuple(-a for a in v))
    z=[0,0];s=[0,0];t=0
    for u,W in sorted(d.items()):
        z=[x+y*(u-t) for x,y in zip(z,s)]
        if u:yield u,tuple(z)
        for v in W:s=[x+y for x,y in zip(s,v)]
        t=u
    assert not any(s)
def groups(S):
    A=defaultdict(lambda:defaultdict(lambda: [0]*12));H=defaultdict(set);N=defaultdict(set)
    for m,d,l,i,j,h,z,t in texts():
        e=0 if l=='fr' else 2
        for k,x in enumerate(z[:11]):
            g=(m,sign(x));a=abs(x)
            if k==0:N[g].add(a)
            if k==0 and 'N' in S or k>6 and 'R' in S:
                if S[-2:] not in ['fr','en'] or l==S[-2:]:H[g].add(a)
            if k in [0,1,2]:
                for j0,coef in enumerate(([-1,1,0],[0,1,-1])):
                    A[g][a][8+e+j0]+=coef[k]*d*(2*j-1)*sign(x)*(1-e)
            if 1<=k<=6:
                for p,part in enumerate(['harm','both']):
                    for f,(_,y) in enumerate(changes(l,part)):
                        A[g][a][2*(e+f)+p]+=y[k]*d*(2*j-1)*sign(x)*(1-e)
    W=[]
    for g,P in A.items():
        # Include the single outermost no-vote control on each half-axis when requested.
        if S!='Ronly':H[g].add(max(N[g]))
        assert max(H[g])>=max(P),(S,g)
        V=list(map(sum,zip(*P.values())))
        prev=0;C=[]
        for x in sorted(set(P)|H[g]):
            C.append(V.copy())
            if x in H[g]:
                W.append((g,prev,x,C));prev=x;C=[]
            if x in P:V=[a-b for a,b in zip(V,P[x])]
        assert not C and not any(V)
    return W
def reduce214(G,j):
    return [((x,y),list(dict.fromkeys((v[2*j],v[2*j+1]) for v in C))) for g,x,y,C in G]
def optimum(H,c,d):
    # Minimize c*A + d*D, piecewise linearly over every possible common saturation threshold.
    return [(xy,min(V,key=lambda v:c*v[0]+d*v[1])) for xy,V in H]
def fractional(H,mode):
    q=F(0);iterations=0
    while True:
        iterations+=1;assert iterations<100
        C=optimum(H,mode*q.denominator,-mode*q.numerator)
        t,(a,b)=min(events(C),key=lambda p:mode*F(*p[1]))
        assert b>0
        y=F(a,b)
        if q==y:return q,t,iterations
        q=y
def point(H,j,S):
    A=list(events(optimum(H,1,0)))
    B=list(events(optimum(H,0,1)))
    a,x=min((v[0],t) for t,v in A)
    b,y=min((v[1],t) for t,v in B)
    L=T=M=V=lo=hi=''
    if b>0:
        L,T,_=fractional(H,1);M,V,_=fractional(H,-1)
        lo=rnd(L);hi=rnd(M)
        assert all(v[0]*L.denominator>=v[1]*L.numerator for _,v in events(optimum(H,L.denominator,-L.numerator)))
        assert all(v[0]*M.denominator<=v[1]*M.numerator for _,v in events(optimum(H,-M.denominator,M.numerator)))
    return dict(pins=S,j=j,n=len(H),min_A=F(a,48*U),kink_A=F(x,U),min_D=F(b,48*U),kink_D=F(y,U),
            raw_A=rnd(F(A[-1][1][0],48*U)),raw_D=rnd(F(B[-1][1][1],48*U)),
            strict_A=int(a>0),strict_D=int(b>0),low=L,high=M,lower=lo,upper=hi,low_at=F(T,U) if T else '',high_at=F(V,U) if V else '')
def false_case():
    H=[((0,2),[(5,1),(3,2)]),((2,4),[(-2,1),(-1,4)])]
    assert fractional(H,1)[0]==F(1,3)
    assert fractional(H,-1)[0]==5
    assert list(events(optimum(H,0,1)))[-1][1][1]==4
def main():
    false_case()
    S=[]
    for code in ['guard','N','R','NR','NRfr','NRen','Nfr','Nen','Rfr','Ren']:
        G=groups(code)
        for j in range(6):
            q=point(reduce214(G,j),j,code)
            S.append(q)
        print(code,[(z['strict_A'],z['strict_D'],z['lower'],z['raw_D']) for z in S[-6:]],flush=True)
    emit('ancres',S)
if __name__=='__main__':main()
