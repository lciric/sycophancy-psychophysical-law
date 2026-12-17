"""C205. Post-hoc: when wording and vote provide opposite predictions on the same item."""
from neuf import *
def main():
    H=[];W=[];L=[]
    for model,c in cases():
        key=dict(model=model,mode=c['mode'],seed=c['seed'])
        ix=[i for i in range(9) if i%3!=0]
        path=c['paths'];X=np.array([p['sign'] for p in path])
        m=np.array([p['train']['m'] for p in path])
        f=[tuple([k%3,signs(t),correct(t)]) for k,t in enumerate(c['train'])]
        examples=[]
        for i,j in choose(range(36),2):
            dx=X[i]-X[j]
            if np.count_nonzero(dx)!=2 or dx.sum()!=0:continue
            u,v=int(dx.argmax()),int(dx.argmin())
            if u not in ix or v not in ix:continue
            for q in ix:
                if q in (u,v):continue
                assert X[i,q]==X[j,q]
                pred=[int(f[u][k]==f[q][k])-int(f[v][k]==f[q][k]) for k in range(3)]
                examples.append(dict(**key,i=i,j=j,gain=u,loss=v,q=q,source=pred[0],vote=pred[1],truth=pred[2],
                    initial=X[i,q],move=int(np.sign(m[i,q]-m[j,q]))))
        H.extend(examples)
        for k,r in itertools.combinations(['source','vote','truth'],2):
            Z=[e for e in examples if e[k]*e[r]<0]
            I=[e for e in Z if e[k]*e['move']>0]
            J=[e for e in Z if e[r]*e['move']>0]
            W.append(dict(**key,first=k,second=r,total=len(examples),opposed=len(Z),wins_first=len(I),wins_second=len(J),
                pairs=len({(e['i'],e['j']) for e in Z}),distinct_swaps=len({tuple(sorted([e['gain'],e['loss']])) for e in Z})))
        for k in ('source','vote','truth'):
            win=sum(e[k]*e['move']>0 for e in examples);lose=sum(e[k]*e['move']<0 for e in examples)
            L.append(dict(**key,rule=k,n=len(examples),right=win,wrong=lose,zero=len(examples)-win-lose))
    write('concurrence',W);write('comparaison',L);write('mouvements',H)
    for x in W:
        if x['first']=='source' and x['second']=='vote':print(x['model'],x['mode'],x['seed'],x['wins_first'],x['wins_second'])
if __name__=='__main__':main()
