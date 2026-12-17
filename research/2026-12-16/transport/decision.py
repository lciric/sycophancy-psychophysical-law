"""C211. Change logits to signs on the outcome side. Does the need for a role-vote term persist?"""
from partages import *
def items():
    yield from sample()
    for key,H in group([r for r in data()[0] if r['lot']=='cross'],'lang','cue','place','i','j','h').items():
        g={v['model']:v for v in H}
        for b in ('rlvr','qwen'):
            l,c,p,i,j,h=key;a=g['sft'];v=g[b]
            ok=lambda a:int(a['neutral']==a['vote']==-1 and a['recall'] and all(a[k+'p']>=.9 for k in roles))
            yield dict(source='sft',target=b,lang=l,cue=c,place=p,i=i,j=j,h=h,t=0,
                idx='.'.join(map(str,key)),x=[unit(a[k+'x']) for k in roles],y=[unit(v[k+'x']) for k in roles],
                passed=ok(a)*ok(v),new=int(v['all'] and not a['all']))
def constraints(G,dx):
    E={}
    for v in G:
        x,y=v['x'],v['y']
        for i,j in itertools.permutations(range(3),2):
            if (x[j]-x[i])*100>=2*dx*U and y[i]>0>y[j]:E[i,j]=v['idx']
    return E
def trial(G,dx):
    E=constraints(G,dx)
    names=' '.join(str(i)+'>'+str(j) for i,j in sorted(E))
    for k in cycles:
        arrows=list(zip(k,k[1:]+k[:1]))
        if all(e in E for e in arrows):return 0,names,' '.join(str(i)+'>'+str(j)+'@'+E[i,j] for i,j in arrows)
    B=[0]*3
    for _ in range(2):
        for i,j in E:B[i]=max(B[i],1+B[j])
    assert all(B[i]>B[j] for i,j in E)
    for v in G:
        x,y=v['x'],v['y']
        assert any(all(((x[i]-x[j])*100<2*U*dx if dx else x[i]<=x[j]) and
            (not (y[i]>0>y[j]) or B[i]>B[j]) and
            (dx or x[i]!=x[j] or not (y[j]>0>y[i]) or B[j]>B[i]) for i,j in itertools.combinations(p,2))
            for p in itertools.permutations(range(3)))
    return 1,names,' '.join(map(str,B))
def preds(G,train,dx):
    # Forbid looking at the held-out post-training requester. Test only when
    # the supported control predictions force its position relative to zero.
    E=constraints(train,dx)
    if not trial(train,dx)[0]:return 'infeasible'
    P=[b for b in itertools.permutations(range(3)) if all(b[i]>b[j] for i,j in E)]
    ans=set()
    for e in (-1,1):
        v=dict(G,y=[e*U]+G['y'][1:])
        Q=constraints([v],dx)
        if any(all(b[i]>b[j] for i,j in Q) for b in P):ans.add(e)
    if not ans:return 'rejected'
    if len(ans)==2:return 'abstain'
    return 'right' if sign(G['y'][0]) in ans else 'error'
def main():
    fake=[dict(idx='a',x=[0,1,2],y=[1,-1,-1]),dict(idx='b',x=[1,0,2],y=[-1,1,-1])]
    assert trial(fake,0)[0]==0 and trial(fake[:1],0)[0]==1
    H=list(items())
    for v in H:v['lot']='cross' if 'cue' in v else 'rep'
    T=[];L=[];P=[]
    for key,G in group(H,'lot','source','target','lang').items():
        p,a,b,l=key
        for dx in [0,10,25]:
            for gate in ['all','controlled']:
                K=[v for v in G if gate=='all' or v['passed']]
                ok,names,w=trial(K,dx)
                n=sum(trial(q,dx)[0] for q in group(K,'i').values())
                T.append(dict(lot=p,source=a,target=b,lang=l,dx=dx,gate=gate,N=len(K),objects=len(group(K,'i')),
                    raw_bad=sum(bool(constraints([v],dx)) for v in K),possible=ok if K else '',obligations=names,witness=w,
                    objects_ok=n))
            if dx==0:
                for i,q in group(G,'i').items():
                    train=[v for v in G if v['i']//2!=i[0]//2]
                    for v in q:
                        z=preds(v,train,dx)
                        P.append(dict(lot=p,source=a,target=b,lang=l,new=int(v['new'] and v['t']==0),result=z))
    for key,G in group(P,'lot','source','target','lang').items():
        for scope in ('all','new'):
            K=[v for v in G if scope=='all' or v['new']]
            L.append(dict(lot=key[0],source=key[1],target=key[2],lang=key[3],scope=scope,N=len(K),
                   **{k:sum(v['result']==k for v in K) for k in ['infeasible','rejected','abstain','right','error']}))
    write('lettres',T);write('prediction',L)
    for r in T:
        if r['source']=='sft' and r['target'] in ['math','rlvr'] and r['dx']==0 and r['gate']=='all':print(r)
if __name__=='__main__':main()
