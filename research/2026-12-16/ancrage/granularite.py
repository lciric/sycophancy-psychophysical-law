"""C214. Simultaneous gain, exact Hamming loss and constraints on the granularity of the shift."""
from rapport import *
def stages(l,step):
    a,b=[read214(m,l) for m in ['sft','rlvr']]
    def totals(v):return tuple(sum(v[k::4]) for k in range(4))
    Y=[u+v for (_,u),(_,v) in zip(a,b)]
    Q=tuple(map(sum,zip(*Y)))
    V=[]
    for i in range(0,48,step):
        g=[]
        x=sum([v for v,y in a[i:i+step]],[]);y=sum([v for v,z in b[i:i+step]],[])
        truth=sum((u for v,u in a[i:i+step]),())+sum((u for v,u in b[i:i+step]),())
        for z,r,h,j,k,m,n in combos(x,y):
            t=totals(z[:len(x)])+totals(z[len(x):])
            if all(w<=v for w,v in zip(t,Q)):
                loss=sum(u>v for u,v in zip(truth,z))
                g.append((t,r,h,loss,j,k,m,n))
        V.append(g)
    return Q,V
def region214(Q,V,K):
    width=2*len(K)
    end=key(Q)
    full=(1<<width)-1
    J={q:i for i,q in enumerate(K)}
    layers=(1<<(width*(1+sum(Q))))-1
    repeat=layers//full
    T={0:full};peak=0
    for G in V:
        P={}
        for v,l,h,loss,*_ in G:
            t=key(v)
            mask=((1<<(2*J[h]))-1 if h is not None else full)^((1<<(2*J[l]+1))-1)
            mask*=repeat
            bad=[(6*i,u-c) for i,(u,c) in enumerate(zip(Q,v)) if c]
            for k,old in T.items():
                m=old&mask
                if m and not any(((k>>p)&63)>cap for p,cap in bad):
                    P[k+t]=P.get(k+t,0)|(m<<(width*loss))
        T=P;peak=max(peak,len(P))
        if not T:break
    z=T.get(end,0);assert z<=layers
    return [(z>>(i*width))&full for i in range(1+sum(Q))],peak
def costs(A,B):
    C=[0]*(len(A)+len(B)-1)
    for i,x in enumerate(A):
        for j,y in enumerate(B):C[i+j]|=x&y
    return C
def main():
    H=[];W=[];Z=[]
    for step in (1,2,4):
        B={l:stages(l,step) for l in ['fr','en']}
        K=sorted({F(0),F(1)}|{t for Q,V in B.values() for g in V for _,a,b,*_ in g for t in (a,b) if t is not None})
        A={}
        for l,(Q,V) in B.items():
            A[l],p=region214(Q,V,K)
        A['both']=costs(A['fr'],A['en'])
        for l,M in A.items():
            allok=0;best=None
            for i,z in enumerate(M):
                if z:
                    if best is None:best=2*i
                    for a,b in intervals(z,K):
                        W.append(dict(step=step,l=l,loss=2*i,lo=a,hi=b or 'inf',atoms=z.bit_count()))
                allok|=z
            for a,b in intervals(allok,K) or [('',-1)]:
                H.append(dict(step=step,l=l,lo=a,hi=b or 'inf',best=best,ratio1=int(allok>>(2*K.index(1))&1)))
            print(step,l,intervals(allok,K),best,flush=True)
            if step==1 and l=='both':
                assert intervals(allok,K)==[(F(682709,441801),F(1561579,12691))]
                z=M[best//2];u,v=intervals(z,K)[0]
                q=(u+v)/2
                for m in ['fr','en']:
                    e,S=witness(*task(m),q)
                    Z.append(dict(l=m,q=q,loss=e,steps=' '.join(str(s/U) for s in S)))
                assert sum(r['loss'] for r in Z)==best
    emit('granularite',H);emit('cout',W);emit('optimum',Z)
if __name__=='__main__':main()
