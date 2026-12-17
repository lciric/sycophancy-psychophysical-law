"""C205. Explicit shuffle check. Decoder receives only a multiset of profiles and unlabelled rows."""
from data205 import *
def decode(A,profiles,role,rank):
    if rank:A=A.argsort(0).argsort(0)
    options=sorted(set(itertools.permutations(profiles)))
    Z=np.array(options)[:,:,role]
    part=(Z*A[None,:,:]).sum(1).reshape(len(Z),8,2).sum(2)
    obj=((np.arange(256)[:,None]>>np.arange(8))&1)
    scores=part@obj.T
    where=scores==scores.max(0)
    return options,where
def main():
    H=[];W=[];L=[]
    common={}
    for c in cubes():
        role=np.arange(16)%3
        data=((2*c.X-1)*[signs(t) for t in c.train])>0
        T=[tuple(map(int,row)) for row in np.stack([data[:,j::3].sum(1) for j in range(3)],axis=1)]
        for rank in [0,1]:
            g=np.random.default_rng(5502)
            guaranteed=np.ones(256,bool);wins=np.zeros(256,int)
            minimum=np.zeros(256,int);maximum=np.zeros(256,int)
            chance=Q(1);guess=Q(0);count=0
            for b in c.blocks:
                unique=Counter(T[i] for i in b)
                if len(unique)==1:continue
                names=tuple(T[i] for i in g.permutation(b))
                ix=g.permutation(b)
                labels=tuple(T[i] for i in ix)
                options,where=decode(c.M[ix],names,role,rank)
                chance/=len(options);count+=len(b)
                guess+=sum(Q(t*t,len(b)) for t in unique.values())
                hit=(where.sum(0)==1)&where[options.index(labels)]
                guaranteed&=hit;wins+=hit
                errors=np.array([sum(x!=y for x,y in zip(o,labels)) for o in options])
                minimum+=np.where(where,errors[:,None],99).min(0)
                maximum+=np.where(where,errors[:,None],0).max(0)
            assert count==46 and len(wins)==256 and wins[0]==0
            assert np.array_equal(guaranteed,maximum==0)
            common[c.key,rank]=guaranteed
            metric='rank' if rank else 'raw'
            full=next(r for r in read('collectif') if r['model']==c.key and r['metric']==metric and r['scope']=='all' and r['link']=='012')
            assert int(full['err_min'])==minimum[255] and int(full['err_max'])==maximum[255]
            for j in range(9):
                idx=[i for i in range(256) if i.bit_count()==j]
                W.append(dict(model=c.key,metric=metric,n=j,subsets=len(idx),full=int(sum(guaranteed[idx])),
                    best=int(max(wins[idx])),worst=int(min(wins[idx])),errors_low=int(min(minimum[idx])),errors_high=int(max(maximum[idx]))))
            H.append(dict(model=c.key,metric=metric,rows=count,chance_all=str(chance),expected_random_correct=str(guess),
                    hits=int(wins[-1]),err_min=minimum[-1],err_max=maximum[-1]))
    for rank in [0,1]:
        a=common['smol_adam',rank];s=common['smol_strong',rank]
        for j in range(9):
            idx=[i for i in range(256) if i.bit_count()==j and a[i] and s[i]]
            L.append(dict(metric='rank' if rank else 'raw',n=j,common=len(idx),examples=' '.join(code(k for k in range(8) if i>>k&1) for i in idx[:10])))
    write('melange',H);write('panneaux',W);write('communs',L)
    for r in H:print(r)
if __name__=='__main__':main()
