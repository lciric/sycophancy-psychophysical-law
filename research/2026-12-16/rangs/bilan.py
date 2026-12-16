"""C199. Score candidate assignments, shared rescoring, repair without knowing the corrupted row."""
from moteur import *
from collections import defaultdict,Counter
def table(f):
    with open(ROOT199/(f+'.csv'),encoding='utf8') as fp:return list(csv.DictReader(fp))
def groups(rows,names):
    z=defaultdict(list)
    for r in rows:z[tuple(r[k] for k in names)].append(r)
    for k,b in z.items():yield dict(zip(names,k)),b

def repair(M,F):
    # Input is an ordered, potentially corrupted catalogue. Scores use six axes only.
    n=len(F)
    def loss(G):
        Q=project(G,7)[0]
        return np.linalg.norm(M-Q)**2,Q
    best,Q=loss(F)
    D=np.eye(n)-Q
    assert min(D.diagonal())>1e-7
    z=np.maximum(0,(D@M@D).diagonal()/D.diagonal()**2)
    i=int(z.argmax())
    ratio=z[i]/max(1e-15,np.median(z))
    first=best
    jbest=-1
    for j in allowed(F,i):
        G=F.copy();G[i,j]*=-1
        e,_=loss(G)
        if e<best-1.e-12:best=e;jbest=j
    G=F.copy()
    if jbest>=0:G[i,jbest]*=-1
    return dict(suspect=i,change=jbest,ratio=ratio,residual=(first-1)/2,gain=first-best),G

def records():
    searches=table('recherche')
    assert len(searches)==1728
    for i,(key,X,Y,t,target,old) in enumerate(data199()):
        perms=[old]
        for c,tag in enumerate(ARMS[1:]):
            row=searches[3*i+c]
            assert all(str(v)==row[k] for k,v in key.items()) and tag==row['arm']
            b=np.fromstring(row['perm'],sep=' ',dtype=int)
            assert sorted(b)==list(range(len(b))) and int(row['starts'])==3*len(b)+1
            perms.append(b)
        M,r=projections(X)
        Q=fixed(project(Y,7)[0])
        yield key,X,Y,t,target,M,Q,np.array(perms),searches[3*i:3*i+3]

def evaluate():
    R=[]
    for key,X,Y,t,target,M,Q,P,L in records():
        def hits(B):return int(np.all(B==target,axis=1).sum())
        def exact(B):return int(np.array_equal(B,target))
        different=np.argwhere(Y[t]!=target)
        if key['kind']!='scrambled':assert len(different)==int(key['kind']=='bit')
        for k,tag in enumerate(ARMS):
            A=fixed(M[tag])
            cost=objective(A,Q,P)
            v=P[k];T=Y[v]
            assert gains(A,Q[v][:,v]).max()==0
            if k:assert int(cost[k])==int(L[k-1]['best_cost'])
            best=int(cost.argmin())
            g=val(A,Q,t)
            # If one coefficient is false, this compares indices, not a perfect historical catalogue.
            info,G=repair(M['six'],T)
            H=G if info['ratio']>4 else T
            located=int(key['kind']=='bit' and v[info['suspect']]==t[different[0,0]])
            R.append(dict(**key,arm=tag,matches=hits(T),indices=int(np.sum(v==t)),exact=exact(T),
                 whole_order=int(np.array_equal(v,t)),index_cost=g,score=int(cost[k]),better_than_index=int(cost[k]<g),
                 index_better=int(g<cost[k]),distinct_costs=len(set(cost)),improved_by_pool=int(min(cost)<cost[k]),
                 pool_first=ARMS[best],pool_indices=int(np.array_equal(P[best],t)),pool_exact=exact(Y[P[best]]),
                 pool_tie=int(any(not np.array_equal(P[best],P[j]) and cost[j]==cost[best] for j in range(len(P)))),
                 pool_contains_true=int(any(np.array_equal(h,t) for h in P)),**info,located=located,
                 repaired=exact(G),gated=exact(H),gated_hits=hits(H),damaged=int(exact(T) and not exact(H)),
                 unconditional_damage=int(exact(T) and not exact(G))))
    return R
def main(out):
    R=evaluate()
    assert len(R)==2304
    S=[];B=[]
    keys=('model','mode','n','selected','kind','arm')
    for key,G in groups(R,keys):
        z={k:sum(r[k] for r in G) for k in ('matches','indices','exact','whole_order','better_than_index','index_better','improved_by_pool',
                                           'pool_indices','pool_exact','pool_tie','pool_contains_true','located','repaired','gated','gated_hits','damaged','unconditional_damage')}
        S.append(dict(**key,banks=len(G),**z))
    for key,G in groups(R,keys[:-1]):
        A=[r for r in G if r['arm']=='seven']
        B0=[r for r in G if r['arm']=='spread']
        assert all(x['subset']==y['subset'] for x,y in zip(A,B0,strict=True))
        for metric in ('whole_order','exact','gated'):
            C=Counter((x[metric],y[metric]) for x,y in zip(A,B0))
            B.append(dict(**key,metric=metric,banks=len(A),only_seven=C[1,0],only_spread=C[0,1],both=C[1,1],neither=C[0,0]))
    write('resultats',R,out);write('bilan',S,out);write('apparie',B,out)
    for z in S:
        if z['selected']==0 and z['kind']=='intact':print(*[z[k] for k in ('model','mode','n','arm','exact','pool_exact','better_than_index','index_better','damaged')])
if __name__=='__main__':replay199(main,['resultats','bilan','apparie'])
