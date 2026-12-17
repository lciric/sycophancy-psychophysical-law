"""C210. Oracle thresholds vs predictions trained out of name-pair blocks."""
from isotone import *
from collections import Counter
grid=(-2,-1,-.5,-.25,0,.25,.5,1,2)
def pick(errors):
    return min(zip(errors,map(abs,grid),grid))[2]
def exclusive(a):
    return a[0] and not any(a[1:])
def oracle(G):
    # A threshold predicts a mistake for x > t. Feasible sets are [lo,hi).
    bounds=[]
    for _,x,y in G:
        l=max([v for v,a in zip(x,y) if not a]+[-math.inf])
        u=min([v for v,a in zip(x,y) if a]+[math.inf])
        if l<u:bounds.append((l,u))
    candidates=[-math.inf]+sorted({l for l,u in bounds})
    # Greedy from the largest left endpoint. Disjoint intervals certify optimality.
    chosen=[]
    for l,u in sorted(bounds,reverse=True):
        if not chosen or chosen[-1]>=u:chosen.append(l)
    assert all(any(l<=t<u for t in chosen) for l,u in bounds)
    best=max((sum(l<=t<u for l,u in bounds),-abs(t),t) for t in candidates)
    return dict(n=len(G),possible=len(bounds),one=best[0],cut=best[2],min_cuts=len(chosen),cuts=' '.join(map(str,chosen)))
def main():
    fake=[({},[-1,-3,-5],[True,False,False]),({},[4,3,1],[True,False,False])]
    assert oracle(fake)['min_cuts']==2 and oracle(fake)['one']==1
    G=[];sens=[]
    for d,a,b in reads():
        x,y=values(a,b,'three')
        d.update(block=d['i']%12//2,condition=(d['body'],d['cue'],d['place']))
        if d['lot']=='cross':G.append((d,x,[t>0 for t in y]))
        z=dict(**d);z.pop('condition')
        for mode in (['three','five'] if d['lot']=='cross' else ['three']):
            X,Y=values(a,b,mode);A=[]
            for e in [0,.01,.1,.25]:
                S,E=opt(X,Y,e,e)
                cuts=[u for u in range(1<<len(X)) if all(u&(1<<i|1<<j) for i,j in E)]
                def cost(k):return min([u.bit_count()-(u&1) for u in cuts if (u&1)==k])
                q=cost(0)-cost(1)
                assert (q>1)==lower(S)[0]
                z[mode+str(e)]=q;A.append(q)
            z[mode+'min']=min(A)
        sens.append(z)
    write('couts',[dict(**r,**{k:'' for k in sens[-1] if k not in r}) for r in sens])
    R=[];H=[];J=[]
    for g,label in [(G,'all'),([v for v in G if exclusive(v[2])],'end'),
                    ([v for v in G if exclusive(v[2]) and not exclusive([x>0 for x in v[1]])],'new')]:
        R.append(dict(group=label,**oracle(g)))
    K=range(3);B=range(6)
    assert len(G)==384
    def score(cuts,pool,rotation,mode='fit'):
        z=Counter(dict(rows=0,errors=0,patterns=0,fp=0,tp=0,miss=0,new_fp=0,new_tp=0,new_miss=0))
        for d,x,y in G:
            b=d['block'];c=d['condition'] if pool else ()
            u=rotation[b]
            t=cuts[b,c]
            if mode=="fit":a=[v>t[(k+u)%3] for k,v in enumerate(x)]
            if mode=='none':a=[False]*3
            if mode=='letters':a=[bool(t[(k+u)%3][int(v>0)]) for k,v in enumerate(x)]
            event=exclusive(y);hit=exclusive(a);new=not exclusive([v>0 for v in x])
            z['rows']+=1;z['errors']+=sum(v!=q for v,q in zip(a,y));z['patterns']+=int(a!=y)
            for k,v in [('fp',hit and not event),('tp',hit and event),('miss',event and not hit)]:
                z[k]+=int(v);z['new_'+k]+=int(v and new)
        assert z['tp']+z['miss']==31 and z['new_tp']+z['new_miss']==15
        return dict(z)
    identity=(0,)*6
    for pool in [False,True]:
        C=sorted({d['condition'] if pool else () for d,x,y in G})
        S={}
        for b,c in itertools.product(B,C):
            Q=[(x,y) for d,x,y in G if d['block']==b and (not pool or d['condition']==c)]
            assert len(Q)==64//len(C)
            for k in K:
                S[b,c,k]=[sum((x[k]>t)!=y[k] for x,y in Q) for t in grid]
        def fit(perm,role):
            d={}
            for b,c in itertools.product(B,C):
                loss=[[sum(g) for g in zip(*(S[i,c,(k-perm[i])%3] for i in B if i!=b))] for k in K]
                d[b,c]=list(map(pick,loss)) if role else [pick([sum(v) for v in zip(*loss)])]*3
            return d
        def letters(role):
            cut={}
            for b,c in itertools.product(B,C):
                Q=[(x,y) for d,x,y in G if d['block']!=b and (not pool or d['condition']==c)]
                def decision(k,v):
                    Y=[y[i] for x,y in Q for i in K if (not role or i==k) and (x[i]>0)==v]
                    return int(2*sum(Y)>len(Y))
                cut[b,c]=[[decision(k,0),decision(k,1)] for k in K]
            return cut
        common=fit(identity,False);full=fit(identity,True)
        assert fit((0,1,2,1,0,2),False)==common
        base={k:[0]*3 for k in common}
        for name,cuts,mode in [('always_correct',base,'none'),('copy',base,'fit'),('common',common,'fit'),
                ('roles',full,'fit'),('coarse_common',letters(False),'letters'),('coarse_roles',letters(True),'letters')]:
            H.append(dict(groups=len(C),method=name,**score(cuts,pool,identity,mode)))
        # Every cyclic relabelling within a block preserves x-y pairing and role score.
        # A global rotation leaves the procedure invariant. Fix block zero without loss.
        for p in itertools.product(K,repeat=5):
            rot=(0,)+p
            t=fit(rot,True)
            J.append(dict(groups=len(C),rotation=''.join(map(str,rot)),**score(t,pool,rot)))
    write('oracle',R);write('prediction',H);write('rotations',J)
    print(R,H)
if __name__=='__main__':main()
