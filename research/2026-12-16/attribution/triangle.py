"""C210. Ratio of shortest to longest squared distance on three fixed coordinates."""
from diametre import *
from operator import itemgetter
import bisect
def triangles(b):
    T,G=panel(b,(3,8,13))
    M=[[0]*128 for _ in range(128)]
    for pool,s in [(T,-1),(G,1)]:
        for d,m in pool:
            i,j=bits(m)
            assert i<j and d>0
            M[i][j]=d*s
    for i,j,k in itertools.combinations(range(128),3):
        a,b,c=M[i][j],M[i][k],M[j][k]
        x,y,z=abs(a),abs(b),abs(c)
        u=min(x,y,z);v=max(x,y,z)
        hit=min(a,b,c)<0
        yield u/v,u,v,hit,int(hit and u==-min(a,b,c))
def fit(B):
    K=[]
    for b in B:K.extend(triangles(b))
    K.sort(key=itemgetter(0))
    assert sum(row[3] for row in K)==sum(row[4] for row in K)==4032*len(B)
    L=[];U=[];lo=F(1);prev=False;gap=F(2);ties=0;a=0;c=1
    for _,x,y,t,_ in K:
        assert x*c>=a*y
        if prev!=t:
            d=F(x*c-a*y,y*c)
            if a:gap=min(gap,d)
            assert d>0
            (L if t else U).append(F(x*c+a*y,2*y*c))
        if x*c==a*y:ties+=1
        prev=t;a=x;c=y
    if prev:U.append(F(2))
    assert len(L)==len(U)
    return L,U,dict(training=' '.join(map(str,B)),n=len(K),runs=len(L),gap=str(gap),ties=ties,
                    min_target=str(min(F(x,y) for _,x,y,t,_ in K if t)),
                    min_rival=str(min(F(x,y) for _,x,y,t,_ in K if not t)))
def main():
    H=[];R=[]
    for B in [[0],[1],[0,1]]:
        L,U,d=fit(B);H.append(d);print(d,flush=True)
        ff=list(map(float,L))
        for test in ([1-B[0]] if len(B)==1 else [2]):
            hit=false=wrong=0
            for z,x,y,t,h in triangles(test):
                j=bisect.bisect_right(ff,z)-1
                while j>=0 and x*L[j].denominator<y*L[j].numerator:j-=1
                while j+1<len(L) and x*L[j+1].denominator>=y*L[j+1].numerator:j+=1
                if j>=0 and x*U[j].denominator<y*U[j].numerator:
                    if t:hit+=h;wrong+=1-h
                    else:false+=1
            R.append(dict(training=d['training'],test=test,targets=4032,hit=hit,false=false,wrong_edge=wrong))
    write('triangle',H);write('transport',R);print(R)
if __name__=='__main__':main()
