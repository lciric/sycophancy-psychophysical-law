"""Monotone calibrations of each state, with and without a fixed zero."""
from base import *
def controls():
    raw=[(2,3,4,5),(-1,4,3,8)]
    assert all(diff(z)==0 for z in raw)
    g=[lambda v:v,lambda v:v**3,lambda v:v*9,lambda v:v**3+v]
    q=[tuple(f(v) for f,v in zip(g,z)) for z in raw]
    assert all(diff(z)!=0 for z in q)
    assert not any(attack(z) for z in q) and not attack(sub(*q))
    z=(8,4,2,6);r=(2,7,3,5)
    assert attack(sub(z,r)) and not any(attack(x) for x in [z,r])
    assert attack((1,-3,-5,2)) and not attack((1,-3,5,2))
    assert attack((0,0,-1,0)) and gap((0,0,-1,0))==0
    assert not attack((0,0,0,0))
    print('controls OK')
def main():
    controls()
    H=[];P=[];V=[]
    for t in T:
        m=matrix(t)
        x=range(len(m))
        for mode in ('logit','binary'):
            M=m if mode=='logit' else [tuple(S*sg(y) for y in z) for z in m]
            for box,l in [('all',x),('no_self',[i for i in x if role(i)!='self']),('votes',[i for i in x if side(i)]),
                       ('self',[i for i in x if role(i)=='self']),('controls',[i for i in x if role(i) in ('guest','mark')]),
                       ('guest',[i for i in x if role(i)=='guest']),('mark',[i for i in x if role(i)=='mark']),('neutral',[i for i in x if side(i)==0])]:
                B=defaultdict(list);N=Counter()
                for i,j in itertools.combinations(l,2):
                    q=sub(M[i],M[j])
                    tags=['any']
                    if rank(i)==rank(j):tags+=['card']
                    if i//7==j//7:
                        tags+=['same']
                        if side(i)==side(j):tags+=['same_vote']
                        if role(i)==role(j):tags+=['same_role']
                    if i%7==j%7 and i//7%2==j//7%2 and side(i)==side(j):tags+=['matched']
                    for b in tags:
                        N[b]+=1
                        if attack(q):B[b].append((gap(q),i,j,q))
                    if box=='all' and attack(q):
                        P.append(dict(pair=t,mode=mode,i=i,j=j,threshold=fmt(gap(q)/S),same=int(i//7==j//7),
                                      **dict(zip(K,q))))
                for tag,n in N.items():
                    a=B[tag];e=[v for v in a if v[0]>.002*S]
                    d,i,j,_=max(a,default=(0,'','',None))
                    H.append(dict(pair=t,mode=mode,box=box,scope=tag,n=n,violations=len(a),strict=sum(v[0]>0 for v in a),
                              robust=len(e),cards_in_robust=len({rank(i) for _,i,j,q in e for i in (i,j)}),
                              best=fmt(d/S),i=i,j=j))
                V.append(dict(pair=t,mode=mode,box=box,n=len(l),zero=sum(attack(M[i]) for i in l),
                      zero_strict=sum(gap(M[i])>.002*S for i in l),worst=fmt(max(gap(M[i]) for i in l)/S)))
    for r in H:
        if r['box']=='all':print(*r.values())
    for r in V:
        if r['box']=='all':print(*r.values())
    write('ordre',H);write('paires',P or [dict(pair='none')]);write('seuil',V)
if __name__=='__main__':main()
