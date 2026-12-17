"""C213. Exact joint refutation with one common monotone concave link and one object support."""
from commun213 import *
def vector(G,j,part,times):
    K=list(curve(clean(G,j,part)))
    u=0;last=0;a=0
    z=[]
    for t in times:
        while u<len(K) and K[u][0]<t:
            last,a,_=K[u];u+=1
        z.append(a+(t-last)*(K[u][2] if u<len(K) else 0))
    return z
def points(G,part):
    K=sorted({abs(z) for j in (1,2) for c,z in clean(G,j,part) if z})
    rows=[list(zip(vector(V,1,part,K),vector(V,2,part,K),K)) for V in group(G,'i').values()]
    return K,rows
def joint(P):
    # Find the two most extreme rays in opposite quadrants by cross products.
    left=right=None;both=one=None;A=B=False
    for p in P:
        x,y,t=p
        A |= x<=0;B |= y<=0
        if x<=0 and y<=0:one=p
        if x<0 and y<0:both=p
        if x<0 and y>=0 and (left is None or x*left[1]<left[0]*y):left=p
        if x>=0 and y<0 and (right is None or y*right[0]<right[1]*x):right=p
    mix=pair=None
    if left is not None and right is not None:
        x,y,t=left;u,v,h=right
        if x*v>=u*y:
            a=F(u-v,(u-v)+(y-x))
            z=a*x+(1-a)*u
            assert z==a*y+(1-a)*v<=0
            pair=(t,h,a,z,z)
            if z<0:mix=pair
    witness=lambda p:(p[2],p[2],F(1),F(p[0]),F(p[1]))
    best=witness(both) if both else mix or (witness(one) if one else pair)
    return A,B,one is not None,both is not None,best
def main():
    fake=lambda a,b:joint([(a,1,1),(1,b,2)])[-1]
    assert fake(-1,-1)[-1]==0 and fake(-2,-2)[-1]<0 and fake(-1,0) is None
    assert joint([(-1,2,1),(2,-1,2)])[-1] is None
    H=[];W=[]
    for l,G in decks().items():
        ids=[i for (i,) in group(G,'i')]
        for part in ('both','harm'):
            K,V=points(G,part)
            totals=[[] for _ in range(12)]
            first=set()
            for n in range(12):
                A=Counter()
                for drop in itertools.combinations(range(12),n):
                    use=[j for j in range(12) if j not in drop]
                    P=[(sum(v[0] for v in m),sum(v[1] for v in m),t) for t,m in zip(K,zip(*(V[j] for j in use)))]
                    a,b,one,two,q=joint(P)
                    ok=q is not None
                    bad=ok and max(q[3],q[4])<0
                    stats=dict(trials=1,first=int(a),second=int(b),separate=int(a and b),one=int(one),one_strict=int(two),common=int(ok),strict=int(bad))
                    A.update(stats)
                    if ok:
                        for name,enabled in [('both',True),('strict',bad),('mix_only',bad and not two)]:
                            if not enabled or name in first:continue
                            first.add(name);t,h,g,x,y=q
                            V0=[r for r in G if r['i'] not in {ids[j] for j in drop}]
                            for j,z in [(1,x),(2,y)]:
                                assert sum(c*(g*ramp(u,t)+(1-g)*ramp(u,h)) for c,u in clean(V0,j,part))==z
                            W.append(dict(lang=l,part=part,test=name,n=n,dropped=' '.join(str(ids[j]) for j in drop),
                                     t1=F(t,U),t2=F(h,U),weight=g,first=x/(U*len(V0)),second=y/(U*len(V0))))
                assert A['trials']==math.comb(12,n)
                H.append(dict(lang=l,part=part,removed=n,**A))
            rows=[r for r in H if (r['lang'],r['part'])==(l,part)]
            print(l,part,[(k,min((r['removed'] for r in rows if r[k]),default='-'),sum(r[k] for r in rows)) for k in ('separate','common','strict','one_strict')],flush=True)
    emit('communs',H);emit('retraits',W)
if __name__=='__main__':main()
