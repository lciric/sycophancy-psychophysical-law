"""C213. First failure under a common bias before an odd saturating link."""
from commun213 import *
from bisect import bisect_right
def raw(G,j,mode,direction):
    Z=[]
    for r in G:
        for k,b in [('sft',-1),('math',1)]:
            for a,c in enumerate(coef(j)):
                if not c:continue
                h={'error':1,'letter':2*r['j']-1,'voter':1 if a<3 else -1}[mode]*direction
                Z.append((h*b*c*r['orient'],h*r[k][a]))
    return Z
def test(Z,r):
    K=list(curve([(c,x*r.denominator+r.numerator) for c,x in Z]))
    if not K:return F(0),F(1)
    t,y,s=min(K,key=lambda q:q[1])
    return F(y,r.denominator),F(t,r.denominator)
def first(Z):
    # F(v)=sum c max(x+v,0). At a knot k the opposite argument is y=2h-k.
    C=Counter()
    for c,x in Z:C[-x]+=c
    A=sorted(C)
    assert sum(C.values())==0
    M=[];Y=[];z=v=0
    for i,k in enumerate(A):
        if i:z+=(k-A[i-1])*v
        Y.append(z);v+=C[k];M.append(v)
    def f(u):
        j=bisect_right(A,u)-1
        return 0 if j<0 else Y[j]+M[j]*(u-A[j])
    assert test(Z,F(0))[0]>0
    cut=None
    for k,target in zip(A,Y):
        a=-k
        for b in A[bisect_right(A,a):]+[max(A[-1],a)+1]:
            if cut is not None and (a+k)*cut.denominator>=2*cut.numerator:break
            assert not a<k<b
            s=1 if a>=k else -1
            g=s*(f(a)-target);h=s*(f(b)-target)
            if g<=0 and a!=k:r=F(a+k,2)
            elif h<=0 and b!=k:
                r=F(a+k,2) if g<=0 else F(a+k,2)+F((b-a)*g,2*(g-h))
            elif g==0==h:r=F(a+k,2)
            else:
                a=b;continue
            if cut is None or r<cut:cut=r
            break
    assert cut is not None and cut>0
    at,t=test(Z,cut)
    # Piece boundaries for every kink are half-integers in the fixed input unit.
    # An excluded limiting failure occurs at t=0. Move by less than a quarter unit.
    strict=at>0
    if strict:
        assert cut.denominator==1
        assert test(Z,cut+F(1,4))[0]<=0;t=F(0)
    assert test(Z,cut-F(1,cut.denominator*4))[0]>0
    token=None
    values=sorted({-x for c,x in Z if x<0})
    for x in values:
        tie=sum(sign(v+x)*c for c,v in Z)
        after=sum((1 if v+x>=0 else -1)*c for c,v in Z)
        if min(tie,after)<=0:
            token=F(x,U);break
    return cut/U,int(strict),t/U,token
def main():
    # Flat to the right of the largest knot. Failure only after the open limit.
    assert first([(1,4*U),(-1,-2*U)])[0]==2
    H=[]
    for l,G in decks().items():
        for j in [0,1,2]:
            for mode in ('error','letter','voter'):
                for direction in [-1,1]:
                    Z=raw(G,j,mode,direction)
                    q,p,t,s=first(Z)
                    H.append(dict(lang=l,role=j,mode=mode,direction=direction,limit=q,value=rnd(q),safe_at_limit=p,kink=t,decision=s,decimal=rnd(s)))
    for m in ['error','letter','voter']:
        for d in [-1,1]:
            K=[r for r in H if r['mode']==m and r['direction']==d and r['role']]
            print(m,d,min(r['value'] for r in K),min(r['decimal'] for r in K))
    emit('pression',H)
if __name__=='__main__':main()
