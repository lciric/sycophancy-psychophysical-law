"""C213. Certify sign over all positive temperature levels and a ratio interval. Integer bounds."""
from commun213 import *
J=1<<88
B=(1<<45)*1000*1000
def ceildiv(n,d):return -((-n)//d)
@lru_cache(maxsize=90000)
def decay(n):
    # J exp(-n/(B U)), adapted from C207. Alternating Taylor at x/2048 and squaring.
    d=B*U
    if n==0:return J,J
    if n>=72*d:return 0,1
    z=J;h=d<<11
    for i in range(18,0,-1):z=J-(n*z)//(h*i)
    l=max(0,z-3);u=min(J,z+3)
    for _ in range(11):l=l*l//J;u=ceildiv(u*u,J)
    return l,u
def form(T):
    D=Counter()
    for c,x in T:D[abs(x)]+=c*sign(x)
    return [(x,d) for x,d in D.items() if d]
def reader(A):
    @lru_cache(None)
    def val(t):
        lo=hi=curv=0
        for x,c in A:
            l,u=decay(x*t)
            a=J*(J-u)//(J+u);b=ceildiv(J*(J-l),J+l)
            lo+=min(c*a,c*b);hi+=max(c*a,c*b)
            curv+=2*abs(c)*x*x*u
        return lo,hi,curv
    return val
def box(lang,j,a,b):
    # beta=1/T_math, q=T_math/T_sft. Prove M(beta)-S(q beta)>0.
    G=decks()[lang]
    M,S=[form(clean(G,j,'both',model)) for model in ('math','sft')]
    m,s=reader(M),reader(S)
    def lin(T):return sum(c*x for x,c in T)
    def cubic(T):return sum(abs(c)*x**3 for x,c in T)
    def full(T):return sum(c for x,c in T)
    def first(T):return min(x for x,c in T)
    low=B>>10
    # |tanh(u/2)-u/2| <= |u|^3 / 24.
    gain=1000*lin(M)-max(a*lin(S),b*lin(S))
    err=1000**3*cubic(M)+b**3*cubic(S)
    while 12*gain*(B*U*1000)**2<=low**2*err:
        assert gain>0
        low//=2
    assert low%1000==0
    high=B
    while min(first(M)*1000,first(S)*a)*high<16*B*U*1000:high*=2
    assert (full(M)-full(S))*2**16>2*sum(abs(c) for x,c in M+S)
    denom=8*(B*U)**2
    count=deep=0
    def certify(l,h,u,v,level=0):
        nonlocal count,deep
        # The transformed region has corners (beta, gamma), gamma=q*beta.
        assert (l*u)%(1000<<14)==(h*v)%(1000<<14)==(l*v)%(1000<<14)==(h*u)%(1000<<14)==0
        x,y=l*u//(1000<<14),h*v//(1000<<14)
        J1=[(l,x),(l,l*v//(1000<<14)),(h,h*u//(1000<<14)),(h,y)]
        gap=min(m(i)[0]-s(j)[1] for i,j in J1)
        assert gap>0,(lang,j,l/B,h/B,u/(1000<<14),v/(1000<<14),gap)
        d1=(h-l)**2*m(l)[2];d2=(y-x)**2*s(x)[2]
        if gap*denom>d1+d2:
            count+=1;deep=max(level,deep);return
        assert level<38
        if d2>d1 and (v-u)*l>u*(h-l) and v-u>1:
            w=(u+v)//2
            certify(l,h,u,w,level+1);certify(l,h,w,v,level+1)
        else:
            assert (h-l)%2==0
            k=(l+h)//2
            certify(l,k,u,v,level+1);certify(k,h,u,v,level+1)
    # Multiply beta grid by an additional fixed power of two for product integrality.
    l=low
    while l<high:
        certify(l,2*l,a*(1000<<14)//1000,b*(1000<<14)//1000)
        l*=2
    return dict(lang=lang,role=j,q_low=F(a,1000),q_high=F(b,1000),small=F(low,B),large=F(high,B),leaves=count,depth=deep)
def witness(lang,j,q,beta):
    f,g=[reader(form(clean(decks()[lang],j,'both',m))) for m in ['math','sft']]
    assert beta*B==int(beta*B) and beta*q*B==int(beta*q*B)
    v=f(int(beta*B))[1]-g(int(beta*q*B))[0]
    assert v<0
    return dict(lang=lang,role=j,q=q,beta=beta,upper=F(v,2*J*48))
def main():
    H=[]
    for l,j,a,b in [('fr',1,3000,4310),('fr',2,4190,4310),('en',1,340,520),('en',2,340,420)]:
        r=box(l,j,a,b);print(r,flush=True);H.append(r)
    W=[witness('en',1,F(338,1000),F(51,40)),witness('fr',2,F(432,100),F(1,1024))]
    emit('certificat',H);emit('hors',W)
if __name__=='__main__':main()
