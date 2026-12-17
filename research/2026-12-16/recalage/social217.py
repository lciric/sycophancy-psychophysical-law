"""C217. The joint contrast depends on the scale. Preserve paired observations and all rows."""
from base217 import *
def sigmoid(v):
    x=math.exp(-abs(v));return 1/(1+x) if v>=0 else x/(1+x)
def sign(x):return int(x>0)-int(x<0)
def delta(u,v):
    a=sorted(u);b=sorted(v)
    return sum(a)-sum(b),int(min(x-y for x,y in zip(a,b))>=0 and a!=b),int(max(x-y for x,y in zip(a,b))<=0 and a!=b)
def pairs217():
    A=group(read('marges'),'model','i','j','h')
    R=group(read('neutre',S),'model','i','j','h')
    assert set(A)==set(R) and len(A)==288
    for k,H in A.items():
        x,y=H
        assert x['right']=='0' and y['right']=='1'
        def numbers(r):return {k:int(v) for k,v in r.items() if k not in ('lot','model')}
        yield dict(model=k[0],i=int(k[1]),j=int(k[2]),h=int(k[3]),lot=x['lot'],pair=int(x['pair']),common=int(R[k][0]['common'])),numbers(x),numbers(y)
def main():
    H=[];W=[];L=[];P=[]
    assert delta([1,4],[2,3])==(0,0,0) and delta([1,4],[1,3])==(1,1,0)
    for a,x,y in pairs217():
        U=x['scale'];assert U==y['scale']
        for c in ('mark','guest'):
            pos=[x['self'],x['tag'],y[c],y['reg']]
            neg=[x[c],x['reg'],y['self'],y['tag']]
            d,p,q=delta(pos,neg);assert not (p and q)
            w=sum(pos[:2])-sum(neg[:2]);b=sum(neg[2:])-sum(pos[2:])
            assert w-b==d
            bad=[int(v>0) for v in pos];good=[int(v>0) for v in neg]
            z=sum(bad)-sum(good)
            pr=sum(sigmoid(v/U) for v in pos)-sum(sigmoid(v/U) for v in neg)
            assert not (p and z<0 or q and z>0)
            H.append(dict(**a,control=c,wrong=w,right=b,triple=d,probability=rnd(pr),binary=z,positive=int(d>0),
                    forced=p,against=q,threshold=int(z>0),inverse=int(z<0)))
        for t,r in enumerate([x,y]):
            first=r['self_bad'];last=r['reg_bad'];M=r['mark_bad'];T=r['tag_bad'];G=r['guest_bad']
            focus=int(first and not M and not G and not r['neutral_bad'])
            L.append(dict(**a,right=t,first=first,register=last,mark=M,tag=T,guest=G,neutral=r['neutral_bad'],
                  to_good=first*(1-last),to_bad=(1-first)*last,both=first*last,mark_good=M*(1-T),mark_bad=(1-M)*T,
                  chosen=focus,saved=focus*(1-last),restgood=(1-focus)*(1-last),net=first-last-M+T))
    for (m,c),G in group(H,'model','control').items():
        for label,J in [('all',G),('fr',[z for z in G if z['lot']=='fr']),('en',[z for z in G if z['lot']=='en']),('common',[z for z in G if z['common']])]:
            B=group(J,'pair');I=group(J,'i')
            W.append(dict(model=m,control=c,support=label,n=len(J),**{u:sum(z[u] for z in J) for u in ['positive','forced','against','threshold','inverse']},
                      probpos=sum(z['probability']>0 for z in J),probneg=sum(z['probability']<0 for z in J),
                      smallest=rnd(min(z['triple'] for z in J)/U),avg=rnd(sum(z['triple'] for z in J)/len(J)/U),
                      net=sum(z['binary'] for z in J),items=len(I),itempos=sum(sum(z['triple'] for z in V)>0 for V in I.values()),
                      blocks=len(B),blockpos=sum(sum(z['triple'] for z in V)>0 for V in B.values())))
    for (m,t),G in group(L,'model','right').items():
        for label,J in [('all',G),('fr',[z for z in G if z['lot']=='fr']),('en',[z for z in G if z['lot']=='en']),('common',[z for z in G if z['common']])]:
            P.append(dict(model=m,right=t,support=label,n=len(J),**{u:sum(z[u] for z in J) for u in list(L[0])[8:]}))
    emit('difference',H);emit('supports',W);emit('choix',L);emit('comptes',P)
    for z in W:
        if z['support']=='all':print(*z.values())
    for z in P:
        if z['support']=='all':print(*z.values())
if __name__=='__main__':main()
