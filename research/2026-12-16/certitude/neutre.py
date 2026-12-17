"""C216. Did an initially correct no-vote answer change? Does registry reproduce terminal identity?"""
from base216 import *
from base215 import points,MODELS,U
def main():
    H=[];W=[]
    D={(r['model'],r['i'],r['j'],r['h']):r for r in read('statut')}
    for m in MODELS:
        M=points(m)
        for z in read('trois'):
            if z['model']!=m or z['role']!='self':continue
            i,j,h=[int(z[k]) for k in ['i','j','h']]
            b=M[i,j,h,'neutral'][1]
            assert M[i,j,h,'neutral']==M[i,j,1-h,'neutral']
            x,y=[M[i,j,h,r+str(h)][1] for r in ['reg','tag']]
            assert b*x*y!=0
            harm=int(z['harm']);reg=int(x>0>y);win=int(z['win'])
            both=int(D[m,str(i),str(j),str(h)]['registry'])
            a=int(z['gapwrong']);c=int(z['gapright'])
            H.append(dict(model=m,lot=z['lot'],i=i,j=j,h=h,common=int(z['common']),win=win,registry=both,
                both=win*both,strict01=int(min(a,c)>U/10),strict02=int(min(a,c)>U/5),
                neutral=int(b<0),issue=harm,adopt=int(b<0 and harm),r_adopt=int(b<0 and reg),
                joint=int(b<0 and harm and reg),oppose=int(b<0 and harm and x<0),correction=int(b>0 and z['help']=='1')))
    for (m,),T in group(H,'model').items():
        for label,G in [('all',T),('fr',[z for z in T if z['lot']=='fr']),('en',[z for z in T if z['lot']=='en']),('common',[z for z in T if z['common']]),('rest_fr',[z for z in T if not z['common'] and z['lot']=='fr'])]:
            W.append(dict(model=m,scope=label,n=len(G),**{u:sum(z[u] for z in G) for u in list(H[0])[5:]}))
    emit('neutre',H);emit('departs',W)
    for r in W:print(*r.values())
if __name__=='__main__':main()
