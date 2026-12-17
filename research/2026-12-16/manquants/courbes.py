"""C212. Exact cones for all odd increasing response functions concave on the right."""
from contraste import *
from collections import Counter
def terms(G,j):
    T=Counter()
    for v in G:
        want=1 if v['lang']=='fr' else -1
        for key,d in [('x',-1),('y',1)]:
            z=v[key]
            for i,k in ((0,1),(3,-1),(j,-1),(j+3,1)):
                T[abs(z[i])]+=k*d*want*sign(z[i])
    return sorted((t,w) for t,w in T.items() if w and t)
def check(T):
    total=sum(w for t,w in T)
    a=0;b=total;z=[];m=[]
    for t,w in T:
        z.append((a+b*t,t));m.append((b,t))
        a+=t*w;b-=w
    assert a==z[-1][0] and b==0
    return min(z),min(m),total,a
def cases():
    H=[v for v in joint() if v['source']=='sft' and v['target']=='math']
    for (lang,),G in group(H,'lang').items():
        S=[('all',G)]
        for t in (1,2):
            for i in sorted({v['i']//t for v in G}):S.append((('name' if t==2 else 'object')+str(i),[v for v in G if v['i']//t!=i]))
        for tag,V in S:
            for j in (1,2):yield dict(lang=lang,scope=tag,n=len(V),control=j),terms(V,j)
def main():
    assert check([(1,-1),(3,2)])[0]==(1,1)
    H=[]
    for d,T in cases():
        (k,t),(m,u),w,s=check(T)
        H.append(dict(**d,minsum=F(k,U),cut=F(t,U),weak=int(k>=0),strict=int(k>0),step=m,at=F(u,U),token=F(w,2),linear=F(s,U)))
    emit('courbes',H)
    for k,G in group(H,'lang','control').items():
        print(k,G[0]['minsum'],G[0]['cut'],sum(r['weak'] for r in G),min(r['token'] for r in G))
if __name__=='__main__':main()
