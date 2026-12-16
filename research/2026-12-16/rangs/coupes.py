"""C199. Post hoc separation by arbitrary permutations, for impossibility diagnostics only."""
from dualite import *
def decode(w,m):
    v=np.zeros(m,dtype='int64')
    for s in w.split():
        i,q=map(int,s.split('='));v[i]=q
    return v
def initial(ordered,base,G,E):
    V=decode(base,16).astype('float64')
    if ordered:V=V[::-1].cumsum()[::-1]
    return V/V.sum()
def cert(X,Z,orders,seed):
    G0,E0,pairs=field(X,Z)
    n=len(Z)
    U=np.linalg.svd(X-X.mean(axis=0),full_matrices=False)[0]
    A=np.rint(100000*U.T[:,:,None]*U.T[:,None,:]).astype('int64')
    B=fixed(project(Z,7)[0]).astype('int64')
    extra=[];seen=set()
    def add(arr):
        for v in arr:
            k=tuple(v)
            if k not in seen and np.sum(v!=np.arange(n))>2:
                extra.append(v.copy());seen.add(k)
    add(orders)
    def extend():
        if not extra:return G0,E0
        T=np.array(extra)
        C=B[T[:,:,None],T[:,None,:]]
        DG=((C-B).reshape(len(T),-1)@A.reshape(16,-1).T)
        DE=np.abs(C-B).sum(axis=(1,2))[:,None]+8*n
        # l1 of perturbation of A, plus residual product. Moved entries only.
        mask=(T[:,:,None]!=np.arange(n)[:,None])|(T[:,None,:]!=np.arange(n)[None,:])
        DA=np.abs(A[:,T[:,:,None],T[:,None,:]]-A[:,None,:,:]).sum(axis=(2,3)).T
        DE=DE+DA+2*mask.sum(axis=(1,2))[:,None]
        return np.vstack([G0,DG]),np.vstack([E0,DE])
    rng=np.random.default_rng(seed)
    trials=0
    for step in range(7):
        G,E=extend()
        # Prioritize the less restricted weights. Nested weights are tested on the identical final pool.
        result=decide(G,E)
        if result['state']!='feasible':break
        weights=initial(0,result['weights'],G,E)
        M=np.rint(np.tensordot(weights,A,axes=1))
        v=linear_sum_assignment(distances(signatures(M),signatures(B)))[1]
        starts=[v]+[rng.permutation(n) for _ in range(12)]
        # Also disturb the true order, to look across a barrier to local search.
        force=np.argpartition(G0@weights,-8)[-8:]
        for j in force:
            x,y=pairs[j]
            a=np.arange(n);a[x],a[y]=y,x;starts.append(a)
        W,depth=improve_all(M,B,np.array(starts))
        trials+=len(W)
        add(W)
    G,E=extend()
    rows=[]
    for ordered in (0,1):
        H,J=face(G,E,ordered)
        d=decide(H,J)
        raw=np.min(H,axis=1)
        stable=np.min(H-J,axis=1)
        mx=int(stable.argmax())
        # If one permutation beats every direction, keep it, even if not used by the game solution.
        sparse=[]
        if d['state']=='excluded':
            w=decode(d['weights'],len(H))
            ids=np.flatnonzero(w)
            def perm(k):
                if k<len(G0):
                    i,j=pairs[k];x=np.arange(n);x[i],x[j]=j,i;return x
                return extra[k-len(G0)]
            sparse=[(int(w[k]),perm(k)) for k in ids]
            if stable[mx]>0:sparse.append((0,perm(mx)))
        rows.append((dict(ordered=ordered,attempts=trials,extra=len(extra),single=int(raw.max()>0),
                          single_stable=int(stable[mx]>0),**d),sparse))
    return rows,extra
def main(out):
    initial_rows=[z for z in csv.DictReader((ROOT/'indices.csv').open(encoding='utf8')) if z['kind']=='intact']
    rows=[];proof=[];entries=[]
    k=0
    for key,X,Y,t,target,old in data199():
        if key['kind']!='intact':continue
        L=initial_rows[2*k:2*k+2];k+=1
        assert all(z['subset']==str(key['subset']) and z['mode']==key['mode'] and z['model']==key['model'] for z in L)
        pre=[np.fromstring(z['permutation'],sep=' ',dtype=int) for z in L]
        assert np.array_equal(pre[0],old)
        order=np.argsort(t)
        result,extra=cert(X,target,[order[v] for v in pre],[199,key['n'],key['subset']])
        for z,certs in result:
            rows.append(dict(**key,**z))
            for w,v in certs:
                proof.append(dict(**key,ordered=z['ordered'],multiplier=w,permutation=' '.join(map(str,v))))
        if k%16==0:print('banks',k,flush=True)
    write('coupes',rows,out);write('preuves',proof,out)
if __name__=='__main__':replay199(main,['coupes','preuves'])
