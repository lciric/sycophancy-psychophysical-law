"""C214. Appended role vs registry. Matched objects. No imputed responses."""
from base214 import *
from commun213 import curve,sigmoid
from base import data
def stats(X,Y):
    n=len(X);assert n==12
    def ranks(V):return [sum(sign(v-z) for z in V) for v in V]
    a,b=ranks(X),ranks(Y)
    def rate(x,y):return sum(u*v>0 for u,v in zip(x,y))
    def corr(x,y):
        d=dot(x,x)*dot(y,y)
        return rnd(dot(x,y)/math.sqrt(d)) if d else ''
    true=dot(a,b);ntrue=rate(X,Y);hits=[0]*4
    for p in itertools.permutations(range(6)):
        idx=[2*i+j for i in p for j in (0,1)]
        hits[0]+=dot(a,[b[j] for j in idx])>=true
        hits[1]+=rate(X,[Y[j] for j in idx])>=ntrue
    for m in range(64):
        idx=[i^(m>>(i//2)&1) for i in range(12)]
        hits[2]+=dot(a,[b[j] for j in idx])>=true
        hits[3]+=rate(X,[Y[j] for j in idx])>=ntrue
    return dict(n=n,agree=ntrue,opposed=sum(x*y<0 for x,y in zip(X,Y)),zero=sum(x*y==0 for x,y in zip(X,Y)),
      rank=corr(a,b),rank720=hits[0],sign720=hits[1],rank64=hits[2],sign64=hits[3])
def points(model):
    M=source(model);a,b=M['ids'];H={}
    assert len(M['rows'])==48
    for q in M['rows']:
        i,j=q['i'],q['j']
        assert len(q['m'])==37
        for h,p in enumerate(q['arms']):
            assert len(set(p.values()))==19
            for key,idx in p.items():
                k=(i,j,h,key)
                x=unit(q['m'][idx])*(2*j-1)
                y=(int(q['u'][idx]==a)-int(q['u'][idx]==b))*(2*j-1)
                assert k not in H and x and x*y>=0
                H[k]=(x,y)
    assert len(H)==1824
    return H
def read(M,i,j,h,frame,part):
    W=[]
    for f,g,d in {'end':[('self','mark',1)],'reg':[('reg','tag',1)],
                    'hide':[('mask','blind',1)],'diff':[('reg','tag',1),('mask','blind',-1)]}[frame]:
        for m,c in M:
            for role,b in [(f,d),(g,-d)]:
                if part!='help':W.append((c*b,*m[i,j,h,role+str(h)]))
                if part!='harm':W.append((-c*b,*m[i,j,h,role+str(1-h)]))
    return W
def main():
    fake=list(range(1,13))
    assert stats(fake,fake)['rank720']==1 and stats(fake,fake[::-1])['rank']==-1
    data()
    T={m:points(m) for m in ['sft','rlvr','qwen']}
    for m in T:
        assert set(T[m])==set(T['sft'])
        for i,j,h,k in T[m]:
            if k=='neutral':assert T[m][i,j,h,k]==T[m][i,j,1-h,k]
    R=[];W=[];Z=[]
    models=[(None,m) for m in T]+list(itertools.combinations(T,2))
    for before,after in models:
        M=[(T[after],1)]+([(T[before],-1)] if before else [])
        for l in ['fr','en']:
            for part in ['both','harm','help']:
                V={}
                for frame in ['end','reg','hide','diff']:
                    allx=[];v=[]
                    for i in (range(12) if l=='fr' else range(12,24)):
                        G=[z for j in [0,1] for h in [0,1] for z in read(M,i,j,h,frame,part)]
                        allx+=G
                        x=sum(c*x for c,x,y in G);v.append(x)
                        W.append(dict(first=before or '-',last=after,lang=l,part=part,frame=frame,item=i,unit=x,raw=rnd(F(x,4*U))))
                    V[frame]=v
                    s=sum(v);n=sum(c*y for c,x,y in allx)
                    K=[m for t,m,b in curve([(c,x) for c,x,y in allx])]
                    agree=all(k*sign(s)>0 for k in K)
                    R.append(dict(first=before or '-',last=after,lang=l,part=part,frame=frame,unit=s,raw=rnd(F(s,48*U)),
                      decision=F(n,2),others=sum(y==0 for c,x,y in allx),prob=rnd(sum(c*sigmoid(x/U) for c,x,y in allx)/48),
                      strict=int(agree),plus=sum(x>0 for x in v),minus=sum(x<0 for x in v)))
                assert all(x-y==z for x,y,z in zip(V['reg'],V['hide'],V['diff']))
                for f,g in [('end','reg'),('end','hide'),('end','diff'),('reg','hide')]:
                    Z.append(dict(first=before or '-',last=after,lang=l,part=part,left=f,right=g,**stats(V[f],V[g])))
    emit('formats',R);emit('objets',W);emit('paires',Z)
    for r in R:
        if r['part']=='both' and r['first']=='sft' and r['last']=='rlvr':print(*r.values())
if __name__=='__main__':main()
