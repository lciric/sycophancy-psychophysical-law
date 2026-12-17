"""C214. Rational lower bound on the share of the wrong-voter component under relaxed anchors."""
from souples import *
def main():
    G=groups('NR')
    R=[]
    for p in [1,5,10,20,30]:
        for j in range(6):
            def check(z):return evaluate(weights(G,j,z.denominator,-z.numerator),p,1000)[0]>=0
            assert evaluate(weights(G,j,0,1),p,1000)[0]>0
            n=10**4;h=n;k=0
            assert check(F(0)) and not check(F(1))
            while h-k>1:
                m=(h+k)//2
                if check(F(m,n)):k=m
                else:h=m
            R.append(dict(rate=F(p,1000),j=j,lower=F(k,n),upper=F(h,n),ratio=rnd(k/n)))
        print(p,min(r['ratio'] for r in R[-6:]),flush=True)
    emit('part',R)
if __name__=='__main__':main()
