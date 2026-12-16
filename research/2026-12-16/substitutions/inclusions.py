"""Sharp whole-card deletions up to arbitrary increasing scales by voice, position and coding."""
from voix import *
from dual import annihilate
def profile(U,tt):
    V={}
    for i,j,h,r in U:
        for t in tt:
            a,b=r[t][:2]
            V[j,h,t,i]=a,b
    return V
def build(U,tt):
    V=profile(U,tt);D={}
    for j,h,t in sorted({k[:3] for k in V}):
        rows={k[3]:r for k,r in V.items() if k[:3]==(j,h,t)}
        cuts=sorted(set(x for r in rows.values() for x in r))
        for i,(a,b) in rows.items():
            D.setdefault((j,h),{}).setdefault(i,{})[t]=tuple(sg(a-b)*int(min(a,b)<u<=max(a,b)) for u in cuts[1:])
    return D
def compare(z):
    return int(any(x>0 for x in z))-int(any(x<0 for x in z))
def basic(d,tt):
    bans={}
    for i in d:
        if len(set(compare(d[i][t]) for t in tt))>1:bans[1<<i]='sense'
    for i,j in itertools.combinations(sorted(d),2):
        if 1<<i in bans or 1<<j in bans:continue
        order=[compare(sub(tuple(map(abs,d[i][t])),tuple(map(abs,d[j][t])))) for t in tt]
        if min(order)<0<max(order):bans[(1<<i)|(1<<j)]='reversal'
    return bans
def contrasts(d,tt,mask):
    cols=[(t,k) for t in tt for k in range(len(next(iter(d.values()))[t]))]
    ids=[(i,r) for i in sorted(d) if mask>>i&1 for r in tt[1:]]
    return [[z for t,k in cols for z in [(int(t==tt[0])-int(t==r))*d[i][t][k]]] for i,r in ids],ids,cols
def candidates(n,bans):
    for drop in range(n+1):
        for out in itertools.combinations(range(n),drop):
            m=(1<<n)-1-sum(1<<i for i in out)
            if all(m&b!=b for b in bans):yield m
def integers(x):
    q=[Q(float(z)).limit_denominator(10**5) for z in x]
    k=math.lcm(*(z.denominator for z in q))
    return [int(z*k) for z in q]
def dot(a,b):return sum(u*v for u,v in zip(a,b,strict=True))
def solution(d,tt,m):
    import numpy as np
    from scipy.optimize import linprog
    L,ids,cols=contrasts(d,tt,m)
    if not L:return True,[1]*len(cols)
    A=np.array(L,dtype=int)
    r=linprog(np.ones(len(cols)),A_eq=A,b_eq=np.zeros(len(ids)),bounds=(1,None),method='highs-ds')
    if r.success:
        z=integers(r.x)
        assert min(z)>0 and all(dot(row,z)==0 for row in L)
        return True,z
    assert r.status==2
    n=len(ids)
    B=np.vstack([A.T,A.sum(1)])
    r=linprog(np.ones(2*n),np.hstack([-B,B]),np.r_[np.zeros(len(cols)),-1],method='highs-ds')
    assert r.success
    y=r.x[:n]-r.x[n:];v=integers(y)
    if min(map(lambda row:dot(row,v),zip(*L)))<0:
        v=annihilate(y,A.T[abs(A.T@y)<1e-8])
    q=[dot(row,v) for row in zip(*L)]
    assert min(q)>=0 and max(q)>0
    return False,v
def solve(U,tt):
    n=len(set(i for i,j,h,r in U));D=build(U,tt)
    assert set(i for i,j,h,r in U)==set(range(n))
    bans={};F=[]
    for key,d in D.items():
        for b,k in basic(d,tt).items():
            bans[b]=k;F.append((key,b,k,''))
    first=next(candidates(n,bans))
    cache={}
    while True:
        m=next(candidates(n,bans));H=[]
        for key,d in D.items():
            u=m&sum(1<<i for i in d)
            if (key,u) not in cache:cache[key,u]=solution(d,tt,m)
            ok,w=cache[key,u]
            if ok:H.append((key,' '.join(map(str,w))))
            else:
                ids=contrasts(d,tt,m)[1]
                b=sum(1<<i for i in {i for (i,t),a in zip(ids,w) if a})
                assert b and b not in bans
                bans[b]='cycle'
                F.append((key,b,'cycle',' '.join(str(v) for (i,t),v in zip(ids,w) if b>>i&1)))
                break
        else:break
    C=Counter(bans.values())
    result=dict(n=n,individual=C['sense'],pairs=C['reversal'],drop_pairs=n-first.bit_count(),
                extra=C['cycle'],drop=n-m.bit_count(),keep=m,removed=' '.join(str(i) for i in range(n) if not m>>i&1))
    return result,F,H
def sample():
    for t,X,pairs in batches():
        if t=='path':continue
        for model,U in X.items():
            for tt in (R,('self','guest'),('self','mark'),('guest','mark')):
                yield dict(sample=t,model=model,voices='-'.join(tt)),U,tt
def fixtures():
    def fake(a):
        return [(i,0,0,{'self':u,'guest':v}) for i,(u,v) in enumerate(a)]
    tt=('self','guest')
    # Constant shift per object is allowed. First object has an exclusive error.
    assert solve(fake([((15,-5),(3,1)),((4,1),(4,3.7))]),tt)[0]['drop']==0
    assert solve(fake([((5,1),(4,2)),((4,2),(5,1))]),tt)[0]['drop']==1
    # A three-voice cycle that no isolated pair of objects detects.
    d=[(0,0,0,dict(self=(5,1),guest=(9,7),mark=(4,2))),
       (1,0,0,dict(self=(4,2),guest=(5,1),mark=(9,7))),
       (2,0,0,dict(self=(9,7),guest=(4,2),mark=(5,1)))]
    z=solve(d,R)[0];assert z['drop_pairs']==0 and z['drop']==1
def main():
    fixtures()
    A=[];B=[];C=[]
    for info,U,tt in sample():
        r,F,H=solve(U,tt)
        A.append(dict(**info,**r))
        for (j,h),b,kind,w in F:B.append(dict(**info,code=j,false_position=h,mask=b,kind=kind,weights=w))
        for (j,h),x in H:C.append(dict(**info,code=j,false_position=h,steps=x))
        if tt==R:print(*info.values(),*r.values())
    write('retraits',A);write('conflits',B);write('echelles',C)
if __name__=='__main__':main()
