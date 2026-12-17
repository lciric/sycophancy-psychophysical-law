"""C214. Refutation by one additional crossed column, or by reducing the number of free intensities."""
from granularite import *
def split(p,k):
    j=(k//2)%2;h=k%2
    return {'total':0,'letter':j,'position':h,'interaction':j^h,'kind':k//4%2,'four':j*2+h}[p]
def basket(l,step,p,subset):
    a,b=[read214(m,l) for m in ['sft','rlvr']]
    def totals(v,ids):
        return tuple(sum(z for k in range(len(ids)) for z in [v[4*k+r]] if split(p,ids[k])==t)
                     for t in subset for r in range(4))
    Y=[];S=[]
    for i in range(0,48,step):
        ids=[t for t in range(i,i+step) if split(p,t) in subset]
        if not ids:continue
        L=[sum([g[t][0] for t in ids],[]) for g in (a,b)]
        truth=[sum((g[t][1] for t in ids),()) for g in (a,b)]
        Y.append(totals(truth[0],ids)+totals(truth[1],ids))
        B={};n=len(L[0])
        for z,r,h,j,k,m,d in combos(*L):
            u=totals(z[:n],ids)+totals(z[n:],ids)
            B[u,r,h]=(u,r,h,0)
        S.append(list(B.values()))
    Q=tuple(map(sum,zip(*Y)))
    V=[[z for z in g if all(x<=y for x,y in zip(z[0],Q))] for g in S]
    return Q,V
def intervals214(step,p):
    groups=sorted(set(split(p,i) for i in range(48)))
    separate=all(len({split(p,k) for k in range(i,i+step)})==1 for i in range(0,48,step))
    B=[(l,*basket(l,step,p,c)) for l in ['fr','en'] for c in ([[t] for t in groups] if separate else [groups])]
    K=sorted({F(0),F(1)}|{t for l,Q,V in B for g in V for _,a,b,*_ in g for t in (a,b) if t is not None})
    R={l:(1<<(2*len(K)))-1 for l in ['fr','en']}
    for l,Q,V in B:
        Z,peak=region214(Q,V,K)
        R[l]&=Z[0]
    R['both']=R['fr']&R['en']
    return {l:intervals(z,K) for l,z in R.items()}
def example(l,q):
    Q,V=stages(l,4)
    for M in [1,2,4,8,16,32,64,128,256,512,1024,2048,4096,8192,16384,32768,65536]:
        P={key([0]*8):(0,())}
        for G in V:
            W={}
            for v,lo,hi,miss,a,b,c,d in G:
                if not(lo<q and (hi is None or q<hi)):continue
                threshold=max(a,F(c,q))
                t=(int(threshold*M/U)+1)*F(U,M)
                if (b is not None and t>=b) or (d is not None and q*t>=d):continue
                bad=[(6*i,u-c0) for i,(u,c0) in enumerate(zip(Q,v)) if c0];k0=key(v)
                for k,(n,s) in P.items():
                    if any(((k>>p)&63)>cap for p,cap in bad):continue
                    if k+k0 not in W or n+miss<W[k+k0][0]:W[k+k0]=(n+miss,s+(t,))
            P=W
        if key(Q) in P:
            e,S=P[key(Q)]
            a,b=[read214(m,l) for m in ['sft','rlvr']]
            Z=[];loss=0
            for i,((x,u),(y,v)) in enumerate(zip(a,b)):
                t=S[i//4]
                assert all(z!=t for z in x) and all(z!=t*q for z in y)
                r=tuple(int(z>t) for z in x)+tuple(int(z>t*q) for z in y)
                Z.append(r);loss+=dist(r,u+v)
            assert tuple(map(sum,zip(*Z)))==Q and loss==2*e
            yield dict(l=l,q=q,grid=M,loss=loss,pressures=' '.join(str(t/U) for t in S))
            if loss==(10 if l=='fr' else 24):return
def main():
    H=[];W=[]
    for n in (1,4,8,48):
        for p in (['total','letter','position','interaction','kind','four'] if n in [1,4] else ['total']):
            B=intervals214(n,p)
            for l,V in B.items():
                H.append(dict(step=n,split=p,lang=l,regions=len(V),intervals=' '.join(str(a)+'..'+str(b or 'inf') for a,b in V)))
            print(n,p,B['both'],flush=True)
    for l in ['fr','en']:
        Z=list(example(l,F(7,2)));W.extend(Z);print(Z[-1],flush=True)
    emit('audit',H);emit('exemple',W)
if __name__=='__main__':main()
