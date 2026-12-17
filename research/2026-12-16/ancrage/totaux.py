"""C214. Exact reachable margins for the four role arms under a common evidence shift."""
from preuve import *
def read214(m,l):
    M=points(m)
    V=[]
    for i in (range(12) if l=='fr' else range(12,24)):
        for j,h in itertools.product(range(2),repeat=2):
            keys=lambda u,v:[M[i,j,h,f+str(t)] for f in [u,v] for t in (h,1-h)]
            V.append(([x for x,y in keys('mask','blind')],tuple(int(y>0) for x,y in keys('reg','tag'))))
    return V
def candidates(x,y,down):
    # Twice the threshold, chosen off all equalities. Zero is available.
    k=sorted(set(x));a=[0,2*k[0]-1,2*k[-1]+1]+[u+v for u,v in zip(k,k[1:])]
    S={}
    for t in a:
        if down and t<0:continue
        z=tuple(int(2*u>t) for u in x)
        if z not in S or abs(t)<abs(S[z]):S[z]=t
    assert set(S)==set(options(x,down))
    return [(v,dist(v,y),t) for v,t in S.items()]
def solve(V,down):
    req=tuple(sum(h) for h in zip(*(y for x,y in V)))
    P={(0,)*len(req):(0,())}
    n=1
    for i,(x,y) in enumerate(V):
        C=candidates(x,y,down)
        W={}
        for p,(d,s) in P.items():
            for z,c,t in C:
                k=tuple(a+b for a,b in zip(p,z))
                if any(v>cap or v+len(V)-1-i<cap for v,cap in zip(k,req)):continue
                if k not in W or d+c<W[k][0]:W[k]=(d+c,s+(t,))
        P=W;n=max(n,len(P))
        if not P:break
    e,s=P.get(req,(-1,()))
    if e>=0:
        assert len(s)==len(V)
        pred=[tuple(int(2*u>t) for u in x) for t,(x,y) in zip(s,V)]
        assert tuple(map(sum,zip(*pred)))==req
        assert sum(dist(g,y) for g,(x,y) in zip(pred,V))==e
        assert all(t>=0 for t in s) or not down
    return dict(target=' '.join(map(str,req)),loss=e,max_states=n,threshold=' '.join(map(str,s)))
def main():
    assert solve([([1,2],(1,0))],True)['loss']==-1
    assert solve([([1,2],(1,0)),([2,1],(0,1))],True)['loss']==2
    H=[]
    for l in ['fr','en']:
        A={m:read214(m,l) for m in ['sft','rlvr','qwen']}
        A['shared']=[(p+r,q+s) for (p,q),(r,s) in zip(A['sft'],A['rlvr'])]
        for m,V in A.items():
            for down in [True,False]:
                z=solve(V,down)
                H.append(dict(lang=l,models=m,helpful=int(down),**z))
                print(l,m,down,z['target'],z['loss'],z['max_states'],flush=True)
    emit('totaux',H)
if __name__=='__main__':main()
