"""C213. Direct checks on the raw margins behind the optimizer-change certificates."""
from boule import *
def integers(s):return [int(w) for w in s.split()]
def atom(V,a,b,i,k,l):
    h=[q for q in range(128) if (q>>a)&1 and not (q>>b)&1][i]
    return sub(V[k][h],V[l][h^(1<<a)^(1<<b)])
def certify(R,z):
    w=integers(z['values'])
    if z['state']=='positive':
        assert len(w)==16 and min(dot(w,q) for q in R.values())>0
    else:
        K=[tuple(map(int,u.split('.'))) for u in z['support'].split()]
        assert z['state']=='zero' and len(K)==len(w) and min(w)>0
        assert all(dot(w,y)==0 for y in zip(*(R[t] for t in K)))
def variation(V):
    seen=set()
    for z in fetch('variation'):
        m=[int(k) for k in z['models'][1:]];a,b=int(z['a']),int(z['b']);s=F(z['tv'])
        assert 0<=s<=1
        seen.add((z['models'],a,b))
        R={}
        for i,k,p,q in itertools.product(range(32),range(len(m)),range(len(m)),range(len(m))):
            X=atom(V,a,b,i,m[k],m[k]);Y=atom(V,a,b,i,m[p],m[q])
            R[i,k,p,q]=[x*(s.denominator-s.numerator)+y*s.numerator for x,y in zip(X,Y)]
        certify(R,z)
    assert len(seen)==4*21
    for z in fetch('bords'):
        u=int(z['base']);d=F(z['d']);R={}
        for i in range(32):
            X=atom(V,0,3,i,u//2,u%2)
            for k in ([0,3] if int(z['paired']) else range(4)):
                Y=atom(V,0,3,i,k//2,k%2)
                R[i,k]=[x*(d.denominator-d.numerator)+y*d.numerator for x,y in zip(X,Y)]
        certify(R,z)
    for (b,),G in group(fetch('listes'),'base').items():
        v=int(b);assert len(G)==len({r['i'] for r in G})
        u=next(F(z['d']) for z in fetch('bords') if z['base']==b and z['state']=='zero')
        T=[F(0)]*16
        for z in G:
            a,r=F(z['positive']),F(z['negative']);i=int(z['i'])
            assert 0<=a<=u and 0<=r<=u and int(z['weight'])>0
            P=[atom(V,0,3,i,(v^t)//2,(v^t)%2) for t in [0,2,1]]
            for j,(x,y,z1) in enumerate(zip(*P)):T[j]+=int(z['weight'])*(x+a*(y-x)+r*(z1-x))
        assert not any(T)
    print('variation and lists verified',flush=True)
def cover(V):
    # A bit is a direction. Intersections certify an admissible direction for all chosen rows.
    A=[[atom(V,0,3,i,k//2,k%2) for k in range(4)] for i in range(32)]
    for z in fetch('temoins'):
        b=int(z['base']);c=list(map(int,z['choices']))
        assert sum((k^b).bit_count() for k in c)==int(z['changes'])
        h=integers(z['support']);w=integers(z['values'])
        assert len(w)==len(h) and min(w)>0
        assert all(dot(w,v)==0 for v in zip(*(A[i][c[i]] for i in h)))
    for (b,),H in group(fetch('couverture5'),'base').items():
        b=int(b);W=[integers(v['w']) for v in H];start=(1<<len(W))-1
        M=[[sum(1<<j for j,w in enumerate(W) if dot(w,v)>0) for v in G] for G in A]
        assert all(u[b]==start for u in M)
        J=[(v[b^1],v[b^2],v[b^3]) for v in M]
        def allgood(i,budget,poss):
            assert poss;count=1
            if budget==1:
                for a,c,_ in J[i:]:
                    assert poss&a and poss&c
                return count+2*(32-i)
            if budget==0:return count
            for j in range(i,32):
                a,c,d=J[j]
                count+=allgood(j+1,budget-1,poss&a)+allgood(j+1,budget-1,poss&c)+allgood(j+1,budget-2,poss&d)
            return count
        n=allgood(0,5,start)
        assert n==sum(math.comb(64,j) for j in range(6))
        print('base',b,'directions',len(W),'covered',n,flush=True)
def main():
    if not __debug__:raise RuntimeError('Assertions required')
    V,L=scaled()
    variation(V);cover(V)
if __name__=='__main__':main()
