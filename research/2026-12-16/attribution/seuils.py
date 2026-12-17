"""C210. Can a common latent order and one moving threshold give ALL the decisions?"""
from isotone import *
from runpy import run_path
_prediction=run_path(str(D/'prevoir.py'))
grid,pick=_prediction['grid'],_prediction['pick']
def nested(V):
    return all(a<=b or b<=a for a,b in itertools.combinations(V,2))
def ranks_exist(X,eps):
    # A common nondecreasing latent order can have equal output values.
    I=list(range(len(X[0])))
    while I:
        choices=[i for i in I if all(x[i]-eps<=x[j]+eps for x in X for j in I)]
        if not choices:return False
        I.remove(choices[0])
    return True
def main():
    # A 3-cycle absent from each pair after interval relaxation.
    fake=[[2,0,1],[1,2,0],[0,1,2]]
    assert not ranks_exist(fake,.5) and all(ranks_exist(q,.5) for q in itertools.combinations(fake,2))
    assert not nested([{0},{1}]) and nested([{0},{0,1},set()])
    R,S,*_=data();write('versions',S)
    H=[];J=[];M=[];Q=[]
    for key,G in group(R,'lot','lang','i','j','h','cue','place').items():
        lot,l,i,j,h,c,p=key
        g={r['model']:r for r in G}
        k=dict(lot=lot,lang=l,i=i,j=j,h=h,cue=c,place=p)
        stages=['sft','rlvr']+(['math','persona'] if lot=='rep' else [])
        assert set(g)==set(stages+['qwen'])
        for wide in range(1+int(lot=='rep')):
            X={m:[g[m][r+'x'+z] for z in ['','2'][:1+wide] for r in roles] for m in g}
            Y={m:[g[m][r+z] for z in ['','2'][:1+wide] for r in roles] for m in g}
            assert all([sign(x) for x in X[m]]==Y[m] and all(Y[m]) for m in g)
            A={m:{i for i,t in enumerate(Y[m]) if t>0} for m in g}
            for ext in (0,1):
                Z=stages+(['qwen'] if ext else [])
                bad=sum(not nested([A[u],A[v]]) for u,v in itertools.combinations(Z,2))
                B=[X[z] for z in Z]
                oracle=all(not conflicts(X['sft'],Y[z],0,0) for z in Z)
                assert not oracle or not bad
                M.append(dict(**k,wide=wide,external=ext,latent=int(not bad),observed=int(oracle),bad=bad,
                         exact=int(ranks_exist(B,0)),robust=int(ranks_exist(B,.1)),
                         pairs_only=int(all(ranks_exist([x,y],.1) for x,y in itertools.combinations(B,2)) and not ranks_exist(B,.1))))
            for m in stages[1:]+['qwen']:
                x=X['sft'];y=Y[m]
                u=A['sft'];v=A[m]
                event=lambda s:s&{0,1,2}=={0}
                new=int(event(v) and not event(u))
                L=max([-math.inf]+[a for a,b in zip(x[1:],y[1:]) if b==-1])
                U=min([math.inf]+[a for a,b in zip(x[1:],y[1:]) if b==1])
                f=0 if L>=U else 1 if x[0]>=U else -1 if x[0]<=L else 0
                poss=int(not conflicts(x,y,0,0))
                assert poss==int(L<U and f*y[0]>=0)
                H.append(dict(**k,wide=wide,last=m,new=new,initial=int(0 in u),possible=poss,nested=int(nested([u,v])),
                  forced_right=int(f==-1),forced_wrong=int(f==1),unknown=int(L<U and f==0),
                  no_controls=int(L>=U),conflict=int(f*y[0]<0),
                  rank=int(x[0]>max(x[1:])),correct_start=int(not u),all_final=int(v=={0})))
    for dims,src,dst in [(('lot','lang','wide','external'),M,Q),(('lot','lang','wide','last'),H,J)]:
        for idx,G in group(src,*dims).items():
            for sample in (['all','new'] if src is H else ['all']):
                B=[r for r in G if sample=='all' or r['new']]
                dst.append(dict(**dict(zip(dims,idx)),sample=sample,N=len(B),
                      **{z:sum(r[z] for r in B) for z in list(G[0])[9:]}))
    write('ordre_commun',Q);write('temoin_seuil',J)
    # Across all six name-pair folds, without estimating standard errors from repeated texts.
    g=[(a['i']//2,v,t) for d,a,b in reads() if a['lot']=='cross' for v,t in zip(*values(a,b,'three'))]
    rows=[]
    for size in [6,5]:
        for keep in itertools.combinations(range(6),size):
            for h in keep:
                S=[(v,y) for b,v,y in g if b in keep and b!=h]
                T=[(v,y) for b,v,y in g if b==h]
                t=pick([sum((v>t)!=(y>0) for v,y in S) for t in grid])
                base=sum((v>0)!=(y>0) for v,y in T)
                loss=sum((v>t)!=(y>0) for v,y in T)
                rows.append(dict(keep=''.join(map(str,keep)),hold=h,threshold=t,n=len(T),base=base,errors=loss,gain=base-loss))
    assert sum(r['errors'] for r in rows if len(r['keep'])==6)==110
    write('blocs',rows)
if __name__=='__main__':main()
