"""Snap an approximate optimal face to a rational vertex and check the matching lower bound."""
from tables import *
def tight(E,levels,approx,ratio,eps=1):
    B={};O={};origin=(-1,0);unk=0
    for j,z in levels.items():
        cuts=[0];shift=[Q(0)]
        for i,(a,b) in enumerate(itertools.pairwise(z)):
            span=Q(approx.get((j,b),0)-approx.get((j,a),0),GRID)
            ideal=min([Q(b-a),ratio*(b-a)],key=lambda x:abs(x-span))
            if abs(ideal-span)>eps:
                cuts.append(i+1);shift.append(Q(0))
            else:shift.append(shift[-1]+ideal)
        cuts.append(len(z))
        for a,b in itertools.pairwise(cuts):
            k=z.index(0) if 0 in z[a:b] else a
            for i in range(a,b):B[j,z[i]]=(j,z[k]) if z[k] else origin;O[j,z[i]]=shift[i]-shift[k]
    pivots={}
    for e in E:
        rhs=-sum(s*O[k] for k,s in e.items())
        d=Counter()
        for k,s in e.items():
            if B[k]!=origin:d[B[k]]+=Q(s)
        d=clean(d)
        while d:
            k=min(d)
            a=d.pop(k)
            if k not in pivots:
                pivots[k]=({j:v/a for j,v in d.items()},rhs/a)
                break
            p,b=pivots[k]
            for j,u in p.items():d[j]=d.get(j,0)-a*u
            rhs-=a*b;d=clean(d)
        else:assert rhs==0
    x={origin:Q(0)}
    for k in sorted(set(B.values())-{origin},reverse=True):
        if k not in pivots:
            x[k]=Q(approx[k],GRID);unk+=1
        else:
            p,b=pivots[k]
            x[k]=b-sum(u*x[j] for j,u in p.items())
    v={k:x[B[k]]+O[k] for k in approx}
    assert check(E,levels,v)==ratio
    return v,unk
def main():
    H=[];Z=[]
    A=defaultdict(dict)
    for r in read('valeurs'):
        if r['test']=='all':A[r['pair'],r['mode']][int(r['net']),int(r['raw'])]=int(r['value'])
    for r in read('bornes'):
        if r['test']!='all':continue
        t,m=r['pair'],r['mode']
        E,levels=build(t,'all',m)
        k=Q(int(r['numerator']),int(r['denominator']))
        a=A[t,m]
        for e in [1,Q(1,100),Q(1,10000),Q(1,10**6),100]:
            try:v,unk=tight(E,levels,a,k,e);break
            except AssertionError:continue
        else:raise AssertionError((t,m))
        d=math.lcm(*(x.denominator for x in v.values()))
        print(t,m,k,unk,d,e,flush=True)
        H.append(dict(pair=t,mode=m,num=k.numerator,den=k.denominator,grid=d,free=unk,epsilon=str(e)))
        for (i,u),x in v.items():Z.append(dict(pair=t,mode=m,net=i,raw=u,value=int(x*d)))
    write('exact',H);write('valeurs_exactes',Z)
if __name__=='__main__':main()
