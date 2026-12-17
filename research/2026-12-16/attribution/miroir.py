"""C210. Opposite designations from rep. Enforce shared recalibration across both."""
from isotone import *
def mirrors(x,y,e):
    assert len(x)==len(y)==6
    U,E=opt(x,y,e,e)
    def cover(mask):
        mask=mask|(mask<<3)
        return all(mask&(1<<i|1<<j) for i,j in E)
    for k in range(4):
        S=[m for m in range(8) if m.bit_count()==k and cover(m)]
        if S:break
    V=lower(S)
    item=dict(incompatible=int(bool(E)),individual=U[0].bit_count(),pairs=k,
        requester=int(V[0]),guest=int(V[1]),mark=int(V[2]),self_any=int(all(t&9 for t in U)),
        self_wrong=int(all(t&1 for t in U)),self_correct=int(all(t&8 for t in U)),
        self_both=int(all((t&9)==9 for t in U)),only_wide=int(V[0] and not all(t&9 for t in U)))
    return item
def main():
    fake=mirrors([1,2,3,4,5,6],[4,2,3,5,6,7],0)
    assert fake['self_wrong'] and fake['requester']
    assert mirrors([1,2,3,4,5,6],[2,1,3,5,4,6],0)['requester']==0
    M={}
    R,S,*_=data()
    for r in R:
        if r['lot']=='rep':
            M.setdefault((r['lang'],r['i'],r['j'],r['h']),{})[r['model']]=r
    assert len(M)==96
    H=[];J=[]
    for key,G in M.items():
        assert set(G)=={'qwen','rlvr','sft','math','persona'}
        # The same wording is regenerated for all six arms in C208's base.data.
        for u,v in [('sft','rlvr'),('sft','math'),('sft','persona'),('sft','qwen'),('math','persona')]:
            a,b=G[u],G[v];lang,i,j,h=key
            x,y=[[r[k+'x'+p] for p in ['','2'] for k in roles] for r in (a,b)]
            strict=int(all(r['neutral']==-1 and r['recall'] and all(r[k+'p'+p]>=.9 for p in ['','2'] for k in roles) for r in [a,b]))
            def exclusive(r,p):return int(r['self'+p]==1 and r['guest'+p]==r['mark'+p]==-1)
            for e in [0,.1]:
                d=mirrors(x,y,e)
                z=dict(first=u,last=v,lang=lang,i=i,j=j,h=h,eps=e,strict=strict,**d)
                z.update(inc=int(a['self']==-1 and b['self']==1),dec=int(a['self']==1 and b['self']==-1),
                    new=int(exclusive(b,'') and not exclusive(a,'')),lost=int(exclusive(a,'') and not exclusive(b,'')),
                    mirror_new=int(exclusive(b,'2') and not exclusive(a,'2')),unreadable=int(any(not r[k+p] for r in [a,b] for k in roles for p in ['','2'])))
                z['assigned_new']=z['new']*d['requester']
                z['assigned_strict']=strict*d['requester']
                z['new_strict']=strict*z['new']
                H.append(z)
    write('miroir',H)
    for key,G in group(H,'first','last','lang','eps').items():
        J.append(dict(first=key[0],last=key[1],lang=key[2],eps=key[3],N=len(G),
                  **{k:sum(r[k] for r in G) for k in list(G[0])[7:]}))
    write('ablations',J);print([v for v in J if v['eps']==.1])
if __name__=='__main__':main()
