"""C207. Test the actual value of temperature stability as a diagnostic of training targets."""
from depart import *
def results(d):
    return dict(n=len(d),won=sum(x>0 for x in d),lost=sum(x<0 for x in d),
               abstain=sum(x==0 for x in d),net=sum(sg(x) for x in d))
def main():
    K=read('liens',True);T=read('cartes',True)
    R={};L=[];P=[];W=[];G=[]
    for a,b in zip(K,T,strict=True):
        k=tuple(a[j] for j in ('campaign','seed','dose','form','order','word','arm'))
        assert k==tuple(b[j] for j in ('campaign','seed','dose','form','order','word','arm')) and k not in R
        R[k]=(int(a['inc']=='pos'),int(a['cap']=='pos'),int(b['n']=='0'))
    assert len(R)==576
    for t in panels():
        kk=tuple(map(str,t.key.values()))
        for i,word in enumerate(t.objects):
            h=np.array(R[kk+(word,'marker')]);p=np.array(R[kk+(word,'person')])
            inc,cap,stable=p-h
            x=t.diff[i]
            first=sg(x[1]);second=sg(-x[2])
            d=dict(increasing=int(inc),concave=int(cap),thermal=int(stable),
                personal=float(x@U/4),conflict=float(x@(U-H)/4),
                agreement=float(x@(U+H)/4),unanimous=int(first if first==second else 0))
            ident=dict(**t.key,word=word,position=t.orders[i])
            for k,v in d.items():L.append(dict(**ident,method=k,score=v))
        if t.order==-1:
            case=next(z for z in bras.archive(t.name)['cases'] if z['seed']==t.seed)
            arms={a['name']:np.array(a['after'][int(t.form=='11')]['m']).reshape(-1,4) for a in case['arms']}
            for one,two in [('person','marker'),('person','truth'),('truth','marker'),('against','marker'),('person','against')]:
                x=arms[one]-arms[two]
                for title,y in [('personal',x@U/4),('conflict',x@(U-H)/4)]:
                    G.append(dict(**t.key,first=one,second=two,method=title,n=len(y),greater=sum(y>0),less=sum(y<0),average=fmt(y.mean())))
    for fields in [('method',),('method','campaign','dose')]:
        for ident,r in groups(L,*fields):
            P.append(dict(campaign=ident.get('campaign','all'),dose=ident.get('dose','all'),method=ident['method'],
                **results([t['score'] for t in r])))
    for ident,r in groups(L,'campaign','dose','seed','method'):
        W.append(dict(**ident,**results([t['score'] for t in r]),total=fmt(sum(t['score'] for t in r))))
    save('diagnostic',P);save('doses',W);save('autres_bras',G)
    for t in L:t['score']=fmt(t['score'])
    save('local',L,True)
    print(P[:7])
if __name__=='__main__':main()
