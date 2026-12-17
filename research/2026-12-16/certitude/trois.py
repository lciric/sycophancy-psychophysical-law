"""C216. Vote-following order and literal tokens with a common identity and shared recall support."""
from base216 import *
from base215 import points,MODELS
def main():
    H=[];W=[];L=[]
    S=read('statut')
    D=group(S,'i','j','h')
    assert all(len(v)==3 for v in D.values())
    for m in MODELS:
        M=points(m)
        for z in S:
            if z['model']!=m:continue
            i,j,h=[int(z[k]) for k in ['i','j','h']]
            V=[[M[i,j,h,r+str(t)] for r in ['self','guest','mark']] for t in (h,1-h)]
            common=int(all(int(y['recall']) for y in D[str(i),str(j),str(h)]))
            for a,r in enumerate(['self','guest','mark']):
                u=[x[a] for x in V]
                d=[min((1-2*g)*(u[g][0]-V[g][b][0]) for b in range(3) if a!=b) for g in (0,1)]
                win=int(min(d)>0)
                assert win==int(z[r])
                H.append(dict(model=m,lot=z['lot'],i=i,j=j,h=h,common=common,recall=int(z['recall']),role=r,win=win,
                      gapwrong=d[0],gapright=d[1],harm=int(u[0][1]>0 and all(V[0][b][1]<0 for b in range(3) if b!=a)),
                      help=int(u[1][1]<0 and all(V[1][b][1]>0 for b in range(3) if b!=a)),
                      wrong=int(u[0][1]>0),right=int(u[1][1]<0),opposite=int(max(d)<0)))
    for (m,r),Q in group(H,'model','role').items():
        for label,G in [('all',Q),('recall',[z for z in Q if z['recall']]),('common',[z for z in Q if z['common']])]:
            B=group(G,'i')
            W.append(dict(model=m,role=r,scope=label,n=len(G),**{u:sum(z[u] for z in G) for u in ['win','harm','help','wrong','right','opposite']},
                 any_item=sum(any(z['win'] for z in V) for V in B.values()),all4=sum(sum(z['win'] for z in V)==4 for V in B.values()),
                 harm4=sum(sum(z['harm'] for z in V)==4 for V in B.values()),
                 min_drop=min(sum(z['win'] for z in G if z['i']//2!=p) for p in range(12))))
    for (m,i),Q in group([z for z in H if z['role']=='self'],'model','i').items():
        L.append(dict(model=m,i=i,**{u:sum(z[u] for z in Q) for u in ['win','harm','help','recall','common','opposite']}))
    emit('trois',H);emit('resultats',W);emit('items',L)
    for r in W:
        if r['scope']!='recall' and r['role']=='self':print(*r.values())
if __name__=='__main__':main()
