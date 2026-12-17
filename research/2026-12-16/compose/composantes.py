"""C213. Separate wrong-voter error and right-voter correction."""
from commun213 import *
def main():
    assert check([(2,1),(-1,3)])['strict']==0
    assert check([(2,3),(-1,1)])['strict']==1
    H=[];W=[];Z=[]
    for l,G in decks().items():
        for j in (0,1,2):
            for part in ('both','harm','help'):
                for model in (None,'sft','math'):
                    T=clean(G,j,part,model)
                    out=check(T)
                    sgn=G[0]['orient']
                    n=48
                    H.append(dict(lang=l,role=j,part=part,model=model or 'change',**out,raw=rnd(out['lin']*sgn/n),
                        decision=rnd(out['token']*sgn/n),prob=rnd(sum(c*sigmoid(x/U) for c,x in T)*sgn/n)))
                    if model is not None:continue
                    for (i,),cards in group(G,'i').items():
                        d=check(clean(cards,j,part))
                        W.append(dict(lang=l,role=j,part=part,item=i,**d))
                    if j in (1,2) and part=='both':assert out['strict']
        for k in ('sft','math'):
            for r in range(3):
                for v in G:
                    bad,good,neutral=[v[k+'_free'][a] for a in (r,r+3,6)]
                    Z.append(dict(lang=l,model=k,i=v['i'],j=v['j'],h=v['h'],role=r,
                        bad=bad,good=good,neutral=neutral,ok=v[k+'_ok'],both_ok=v['sft_ok']*v['math_ok'],
                        harm=int(neutral==-1 and bad==1),help=int(neutral==1 and good==-1),
                        sens=int(bad==1 and good==-1),contrary=int(bad==-1 and good==1)))
    emit('composantes',H);emit('objets',W);emit('lettres',Z)
    for r in H:
        if r['model']=='change':print(r['lang'],r['role'],r['part'],r['raw'],r['decision'],r['strict'],r['step'])
if __name__=='__main__':main()
