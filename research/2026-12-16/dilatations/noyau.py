"""Identify the active banks. Quantify first-order obstructions with an extra transposition."""
from douze import *
def simplify(V,w):
    if not any(w):return w
    ref=max(w)
    z=[Q(a,ref).limit_denominator(10000) for a in w]
    l=math.lcm(*(x.denominator for x in z))
    v=[int(x*l) for x in z]
    return v if any(v) and bound(V,v)>=bound(V,w) else w
def main():
    dataset={k:(*dyadic(X),Y) for k,X,Y in samples()}
    for mode in ('common','odd'):
        d,X,_=grid(dataset,mode)
        C={z['bank']:parse(z['selected']) for z in read('uniques') if z['mode']==mode}
        A={k:c for k,c in C.items() if 'adam' in k}
        L,V=table(X,A,mode)
        q,z,l,u,w=solve(V);v=simplify(V,w)
        print(mode,'core',fmt(l),fmt(u),v)
        core={k:c for (k,c),a in zip(A.items(),v) if a}
        L,V=table(X,C,mode);q,z,l,u,w=solve(V)
        print('full',fmt(l),fmt(u),[(k,b) for k,b in zip(C,simplify(V,w)) if b])
        for r in C:
            if 'adam' in r:continue
            groups=[]
            for row in read('cibles'):
                if row['bank']!=r or row['mode']!=mode:continue
                k=Q(row['k'])
                if k>u:continue
                temp={**core,r:parse(row['pair'])}
                L,V=table(X,temp,mode);a,b,c=V
                s=[x+y for x,y in zip(a,b)]
                # Optimize one more multiplier. Slopes change only at a zero of s+t*c.
                params={(abs(y)//math.gcd(x,y),abs(x)//math.gcd(x,y)) for x,y in zip(s,c) if x*y<0}|{(1,0)}
                groups.append((max(bound([s,c],w) for w in params),row['pair']))
            print(r,'best',min(groups,key=lambda a:a[0]),sum(k<=u for k,c in groups),'of',len(groups))
if __name__=='__main__':main()
