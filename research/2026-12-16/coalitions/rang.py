"""C205. Integer ordinal audit. Differences of adjacent ordered margins imply all ranks."""
import separer as lp
from data205 import *
def build(c):
    B=((2*c.X-1)*[signs(t) for t in c.train]<0).sum(1)
    Q2=np.column_stack([c.X]+[c.X[:,i]*c.X[:,j] for i,j in choose(range(7),2)])
    T=c.X[:,0]*c.X[:,3]*c.X[:,6]
    W=np.eye(8,dtype=int)[B]
    return B,T,{'both':np.c_[Q2,T,W],'count':np.c_[Q2,W],'036':np.c_[Q2,T]}
def ordinal(c,E,d,group):
    for i,j in E:
        yield {(k,):int(v) for k,v in enumerate(d[i]-d[j]) if v}
def adjacent(c,q,within):
    Z=[]
    for block in (c.blocks if within else [np.arange(128)]):
        order=block[c.M[block,q].argsort()]
        groups=itertools.groupby(order,key=lambda i:int(c.M[i,q]))
        tiers=[list(idx) for _,idx in groups]
        for lo,hi in zip(tiers,tiers[1:]):
            Z.extend((int(b),int(a)) for a in lo for b in hi)
    return Z
def elementary(c,B,T):
    # For equal count and equal T, group swaps by their shared displacement.
    S=defaultdict(list)
    for i,j in choose(range(128),2):
        if B[i]==B[j] and T[i]==T[j]:
            S[tuple(c.X[i]-c.X[j])].append((i,j))
    grounds=[]
    for g in S.values():
        if len(g)<4:continue
        buckets=defaultdict(list)
        for a,b in choose(g,2):buckets[tuple(c.X[a[0]]+c.X[b[0]])].append((a,b))
        for t in buckets.values():
            for (a,b),(u,v) in choose(t,2):grounds.append([a,b,u,v])
    I=np.array(grounds)
    V=c.M[I[:,:,0]]-c.M[I[:,:,1]]
    s=np.sign(V)
    mask=(s[:,0]==s[:,1])&(s[:,2]==s[:,3])&(s[:,0]*s[:,2]<0)
    strength=np.min(abs(V),axis=1)*mask
    for q in range(16):
        w=int(strength[:,q].argmax());k=int(mask[:,q].sum())
        if k:
            z=I[w]
            # Integer check of all columns of the largest class, independent of the search.
            F=build(c)[2]['both']
            assert np.all(s[w,:,q]@(F[z[:,0]]-F[z[:,1]])==0)
            yield dict(model=c.key,q=q,candidates=len(I),found=k,minimum=fmt(strength[w,q]/c.scale),
                pairs=' '.join(str(i)+'-'+str(j) for i,j in z),gap=' '.join(map(str,V[w,:,q])),scale=c.scale)
def main():
    H=[];W=[];L=[];used=set()
    audit='--check' in sys.argv
    path=D/'ordres.json.gz'
    obj=json.loads(gzip.decompress(path.read_bytes())) if audit else {}
    old=lp.vectors
    lp.vectors=ordinal
    try:
        for c in cubes():
            B,T,A=build(c)
            W.extend(elementary(c,B,T))
            for q in range(16):
                for within in [1,0]:
                    E=adjacent(c,q,within)
                    for family,F in A.items():
                        key=f'{c.key}.{q}.{within}.{family}'
                        if not audit:obj[key]=lp.solve(c,E,F,False)
                        used.add(key)
                        ok,v=obj[key]
                        lp.verify(c,E,F,False,obj[key])
                        H.append(dict(model=c.key,q=q,within=within,family=family,comparisons=len(E),ok=ok))
                        if family=='both' and not ok:
                            L.append(dict(model=c.key,q=q,within=within,size=len(v),min_gap=fmt(min(c.m[E[i][0],q]-c.m[E[i][1],q] for i,n in v)),
                                 relations=' '.join(f'{n}*({E[i][0]}-{E[i][1]})' for i,n in v)))
            print(c.key,'elementary',sum(x['model']==c.key for x in W),'feasible',Counter((x['within'],x['family']) for x in H if x['model']==c.key and x['ok']),flush=True)
    finally:lp.vectors=old
    if not audit:path.write_bytes(gzip.compress(json.dumps(obj,separators=(',',':')).encode(),mtime=0))
    assert set(obj)==used
    write('ordre',H);write('temoins',W);write('objections',L)
    print(len(used),path.stat().st_size)
if __name__=='__main__':main()
