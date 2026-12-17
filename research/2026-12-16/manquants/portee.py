"""C212. Worst changes in card weights, target logits and scale over the full response cone."""
from courbes import *
def expand(G,j):
    E=[]
    for v in G:
        want=1 if v['lang']=='fr' else -1
        for key,d in [('x',-1),('y',1)]:
            z=v[key]
            for i,k in ((0,1),(3,-1),(j,-1),(j+3,1)):
                E.append((v['i'],key,k*d*want*z[i]))
    return E
def robust(V,u):
    # shift *all* signed contributions down, not just survivors of cancellation
    H=Counter()
    for _,_,x in V:
        z=x-u
        if z:H[abs(z)]+=sign(z)
    T=sorted((x,k) for x,k in H.items() if k)
    return check(T)[0][0]>0 if T else False
def error(V):
    unit=2**14 # 2^-26 in logit
    lo=0;hi=1<<26
    assert robust(V,0) and not robust(V,hi*unit)
    while hi>lo+1:
        c=(lo+hi)//2
        if robust(V,c*unit):lo=c
        else:hi=c
    return lo/2**26,hi/2**26
def ramp(x,t):return max(-t,min(t,x))
def scan(V):
    items=sorted({i for i,k,x in V})
    vals=sorted(set(abs(x) for i,k,x in V if x))
    start=F(0);end=None;fails=False;weight=[];deletes=[]
    for t in vals:
        R={i:0 for i in items};a=b=0
        for i,k,x in V:
            z=ramp(x,t);R[i]+=z
            if k=='x':a+=z
            else:b+=z
        total=sum(R.values())
        if a<0:end=-F(b,a) if end is None else min(end,-F(b,a))
        if a>0:start=max(start,-F(b,a))
        if not a and b<=0:fails=True
        if total<=0:return None
        weight.append((F(total,sum(map(abs,R.values()))),F(t,U)))
        left=total
        for n,i in enumerate(sorted(items,key=lambda j:-R[j]),1):
            left-=R[i]
            if left<=0:
                if n<len(items):deletes.append((n,F(t,U),' '.join(map(str,sorted(items,key=lambda j:-R[j])[:n])),F(left,U)))
                break
    assert not fails
    d,v=min(weight)
    n,t,R,z=min(deletes,default=(len(items),'','',''))
    return dict(relative=d,pct=round(float(d)*100,5),kink=v,remove=n,at=t,objects=R,left=z,
                low=start,high=end,lower=rnd(start),upper=rnd(end) if end is not None else 'inf')
def main():
    H=[];W=[];Z=[]
    for (a,b,l),G in group(list(joint()),'source','target','lang').items():
        for j in (1,2):
            T=terms(G,j);v=check(T)[0]
            V=expand(G,j)
            Z.append(dict(source=a,target=b,lang=l,control=j,strict=int(v[0]>0),minsum=F(v[0],U),cut=F(v[1],U)))
            if (a,b)!=('sft','math'):continue
            R=scan(V)
            assert R
            H.append(dict(lang=l,control=j,**R))
            for omit in [-1]+sorted({r['i']//2 for r in G}):
                lo,hi=error([v for v in V if v[0]//2!=omit])
                W.append(dict(lang=l,control=j,omit=omit,safe=lo,fails=hi))
    emit('portee',H);emit('incertitude',W);emit('versions',Z)
    print([(d['lang'],d['control'],d['pct'],d['remove'],d['lower'],d['upper']) for d in H])
    print('all',min(d['safe'] for d in W if d['omit']==-1),'deletion',min(d['safe'] for d in W))
if __name__=='__main__':main()
