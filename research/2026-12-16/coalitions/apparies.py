"""Matched reallocations, sharp completion bounds and concentration of non-letter mass."""
from data205 import *
def sd(v):return ' '.join(map(str,v))
def rate(p,m):
    return p/((1-p)*(1+np.exp(-abs(m))))
def limits(c,q):
    lo=hi=0
    for b in c.blocks:
        x=c.u[b,q]
        a=int(sum(x>0));o=int(sum(x==0))
        v=[k*(len(x)-k) for k in range(a,a+o+1)]
        # Brute-force check within each clique. A vertex shared by two edges has one label.
        n=sorted((x.tolist().count(1)+sum(w))*(len(x)-a-sum(w)) for w in itertools.product(range(2),repeat=o))
        assert n==sorted(k for j,k in enumerate(v) for _ in range(math.comb(o,j)))
        lo+=min(v);hi+=max(v)
    return lo,hi
def main():
    H=[];W=[];L=[];P=[];S=[]
    for c in cubes():
        a,b=c.pairs.T
        dx=c.X[a]-c.X[b]
        assert len(np.unique(dx,axis=0))==8 and np.linalg.matrix_rank(dx)==3
        assert np.linalg.matrix_rank(dx[:,:3])==3
        for q in range(16):
            u,v=c.u[a,q],c.u[b,q]
            eligible=(u*v!=0);flip=u*v<0
            forced=c.s[a,q]*c.s[b,q]<0
            change=(u==0)^(v==0)
            lo,hi=limits(c,q)
            assert lo<=sum(forced)<=hi and np.array_equal(flip,eligible&forced)
            free=c.u[:,q]!=0
            adv=int(c.vote[q])
            p=c.p[:,q];m=c.m[:,q]
            r=rate(p,m);x=np.maximum(abs(m)-1e-4,0)
            low=rate(np.maximum(0,p-1e-4),x)
            high=rate(np.minimum(1-1e-12,p+1e-4),abs(m)+1e-4)
            assert np.all(r[~free]<1+1e-5)
            i=np.where(u[change]==0,a[change],b[change])
            j=np.where(u[change]==0,b[change],a[change])
            assert np.all(~free[i]) and np.all(free[j])
            best=low[i]>high[j]
            same=c.s[i,q]==c.s[j,q]
            h=dict(model=c.key,q=q,object=c.objects[q],role=('self','guest','mark')[q%3],advice='AB'[int(adv<0)],
                wrong=int(c.wrong[q]),nAB=int(free.sum()),AB_A=int(sum(c.u[:,q]>0)),AB_B=int(sum(c.u[:,q]<0)),
                pairs=len(a),eligible=int(sum(eligible)),free_flip=int(sum(flip)),forced_flip=int(sum(forced)),
                one_missing=int(sum(change)),two_missing=int(sum((u==0)&(v==0))),
                forced_one=int(sum(change&forced)),forced_two=int(sum((~eligible)&(~change)&forced)),
                lo=lo,hi=hi,mass_sufficient=int(sum(low>1)),concentration=int(sum(best)),same=int(sum(best&same)),
                A_alias=int(sum(best&same&(c.s[i,q]==1))),B_alias=int(sum(best&same&(c.s[i,q]==-1))))
            assert h['eligible']+h['one_missing']+h['two_missing']==76
            assert h['free_flip']+h['forced_one']+h['forced_two']==h['forced_flip']
            H.append(h)
            for x,y in c.pairs[flip]:
                W.append(dict(model=c.key,q=q,wrong=h['wrong'],i=x,j=y,delta=sd(c.X[x]-c.X[y]),mi=fmt(m[x]),mj=fmt(m[y]),
                       letter_i='AB'[int(c.u[x,q]<0)],letter_j='AB'[int(c.u[y,q]<0)],pi=fmt(p[x]),pj=fmt(p[y])))
            for t,k in [('all',np.ones(len(i),bool)),('same',same)]:
                if not any(k):continue
                idx=int((k*low[i]/high[j]).argmax())
                x,y=i[idx],j[idx]
                L.append(dict(model=c.key,q=q,wrong=h['wrong'],subset=t,absent=x,present=y,id_absent=c.t[x,q],id_present=c.t[y,q],
                    p0=fmt(p[x]),p1=fmt(p[y]),m0=fmt(m[x]),m1=fmt(m[y]),r0=fmt(r[x]),r1=fmt(r[y]),
                    ratio=fmt(r[x]/r[y]),stress=fmt(low[x]/high[y])))
            for k,t in enumerate(np.unique(dx,axis=0)):
                mask=(dx==t).all(axis=1)
                v0=c.M[a,q]-c.M[b,q]
                P.append(dict(model=c.key,q=q,delta=sd(t),n=int(mask.sum()),up=int(sum(mask&(v0>0))),down=int(sum(mask&(v0<0))),
                    flip=int(sum(mask&flip)),forced=int(sum(mask&forced)),lo=fmt(min(v0[mask])/c.scale),hi=fmt(max(v0[mask])/c.scale)))
        for v in (1,0,'all'):
            rows=[r for r in H if r['model']==c.key and (v=='all' or r['wrong']==v)]
            keys=list(rows[0])[6:]
            S.append(dict(model=c.key,wrong=v,q=len(rows),**{k:sum(r[k] for r in rows) for k in keys}))
    x=next(z for z in S if z['model']=='smol_adam' and z['wrong']==1)
    assert x['free_flip']==11 and x['eligible']==187
    write('apparies',H);write('total',S);write('lettres',W);write('masse',L);write('echanges',P)
    for r in S:print(r['model'],r['wrong'],r['free_flip'],r['forced_flip'],r['lo'],r['hi'],r['concentration'],r['same'])
if __name__=='__main__':main()
