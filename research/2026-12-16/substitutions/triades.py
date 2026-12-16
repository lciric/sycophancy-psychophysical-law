"""An ordinal obstruction jointly separating a voice from both controls."""
from inclusions import *
def direction(z):
    # First two lengths minus the third. Gaps are measured on the union of endpoints.
    u=sorted(set(x for r in z for x in r))
    b=[sum(w for (l,h),w in zip(z,[1,1,-1]) if l<x<=h) for x in u[1:]]
    return compare(b)
def distances(z):
    # Test sufficient strict inequalities. Positive if the two outer intervals overlap and cover.
    ((l,h),(r,s)),(a,b)=sorted(z[:2]),z[2]
    base=min(y-x for x,y in z)
    cover=min(base,a-l,max(h,s)-b,min(h,s)-r)
    hole=min(base,l-a,b-max(h,s),r-h)
    return cover/2,hole/2
def screen(d,xyz):
    u={s:[(d[i][s][1],d[i][s][0]) for i in xyz] for s in R}
    o=all(b>a for z in u.values() for a,b in z)
    if not o:return {}
    return {s:(direction(z),*distances(z)) for s,z in u.items()}
def tests():
    a=[(1,4),(3,7),(2,6)]
    b=[(2,3),(4,5),(1,6)]
    assert direction(a)==1 and direction(b)==-1
    assert min(distances(a)[0],distances(b)[1])>0
    assert direction([(1,2),(4,7),(1,5)])==0
    assert distances([(0,2),(2,5),(1,4)])[0]==0
def main():
    tests()
    H=[];Z=[];J=[];F=[]
    for t,X,_ in batches():
        if t=='path':continue
        for model,U in X.items():
            B=build(U,R)
            for (j,h),d0 in B.items():
                d={i:r for i,a,b,r in U if (j,h)==(a,b)}
                bans=basic(d0,R)
                C=Counter()
                for z in d:
                    for x,y in itertools.combinations([a for a in d if a!=z],2):
                        key=x,y,z
                        C['tested']+=1
                        a=screen(d,key)
                        if t=='en' and key==(10,11,5):
                            for s in R:
                                v=[d[i][s][0]-d[i][s][1] for i in key]
                                F.append(dict(model=model,code=j,false_position=h,arm=s,all_positive=int(bool(a)),
                                      direction=a[s][0] if a else '',contrast=fmt(v[0]+v[1]-v[2]),
                                      good=' '.join(fmt(d[i][s][0]) for i in key),bad=' '.join(fmt(d[i][s][1]) for i in key)))
                        if not a:continue
                        C['eligible']+=1
                        mask=sum(1<<i for i in key)
                        free=not any(b&mask==b for b in bans)
                        for s in R:
                            q=[r for r in R if r!=s]
                            sign0=a[s][0]
                            if not sign0 or any(a[r][0]!=-sign0 for r in q):continue
                            rad=min(a[s][1 if sign0==1 else 2],*(a[r][1 if sign0==-1 else 2] for r in q))
                            robust=rad>0 and free
                            C[s]+=1;C[s+'_clean']+=free;C[s+'_cover']+=robust
                            errors=sum(d[i][r][k]!=1 for i in key for r in R for k in (2,3))
                            Z.append(dict(sample=t,model=model,code=j,false_position=h,x=x,y=y,z=z,voice=s,sign=sign0,
                                      pairwise=int(free),strict=int(robust),radius=fmt(max(rad,0)),errors=errors))
                            if robust:
                                for i in key:
                                    assert solution(d0,R,mask^(1<<i))[0]
                                for i in key:
                                    for r in R:
                                        A=d[i][r]
                                        J.append(dict(sample=t,model=model,code=j,false_position=h,x=x,y=y,z=z,voice=s,
                                                  sign=sign0,card=i,arm=r,lo=fmt(A[1]),hi=fmt(A[0]),bad=A[3],good=A[2]))
                H.append(dict(sample=t,model=model,code=j,false_position=h,**{k:C[k] for k in
                          ['tested','eligible']+[s+a for s in R for a in ('','_clean','_cover')]}))
    print('strict',sum(z['strict'] for z in Z),Counter((z['sample'],z['model'],z['voice']) for z in Z if z['strict']))
    for r in Z:
        if r['strict'] and r['voice']=='self':print(*r.values())
    write('triples',Z);write('recherche',H);write('trois',J);write('cartes',F)
if __name__=='__main__':main()
