"""C206. Complete the common-axis audit after parity filtering. Exact certificates."""
from comptes import *
import dual
def survivors(masks,k):
    hit=[sum(1<<j for j,t in enumerate(masks) if (t>>i)&1) for i in range(64)]
    def walk(prefix,start,active):
        if len(prefix)==k:
            if active==0:yield tuple(prefix)
            return
        for i in range(start,65-(k-len(prefix))):
            yield from walk(prefix+[i],i+1,active&hit[i])
    return list(walk([],0,(1<<len(masks))-1))
def features(c,Z,p):
    x=c.X
    Q2=np.stack([x[:,i]*x[:,j] for i,j in choose(range(7),2)],1)
    T=x[:,0]*x[:,3]*x[:,6]
    groups=np.unique(Z[:,p],axis=0,return_inverse=True)[1].reshape(-1)
    F=np.c_[x,Q2,T,np.eye(max(groups)+1,dtype=int)[groups]]
    return groups,F
def adjacent(c,q,groups=None):
    if groups is None:groups=np.zeros(128,int)
    E=[]
    for i in range(max(groups)+1):
        block=np.where(groups==i)[0]
        ts=[list(s) for _,s in itertools.groupby(block[c.M[block,q].argsort()],key=lambda j:int(c.M[j,q]))]
        for lo,hi in zip(ts,ts[1:]):E.extend((int(b),int(a)) for a in lo for b in hi)
    return E
def main():
    H=[];W=[];L=[]
    file=D/'separations.json.gz'
    readback='--check' in sys.argv
    certs=json.loads(gzip.decompress(file.read_bytes())) if readback else {}
    used=set()
    def test(c,Z,p,q,restricted):
        g,F=features(c,Z,p)
        E=adjacent(c,q,g if restricted else None)
        if restricted:F=F[:,:29]
        key=c.key+'_'+enc(p)+f'_{q}_{restricted}'
        if key not in certs:
            assert not readback,key
            certs[key]=dual.solve(c,E,F,False)
        used.add(key)
        z=certs[key]
        dual.verify(c,E,F,False,z)
        if not z[0]:
            score=min(c.M[E[j][0],q]-c.M[E[j][1],q] for j,n in z[1])
            assert score>0
            W.append(dict(model=c.key,axes=enc(p),text=q,within=restricted,support=len(z[1]),gap=int(score),scale=c.scale))
        return z[0]
    for c in cubes():
        Z=axes(c)
        masks=[int(t['mask'],16) for t in read('collectifs') if t['model']==c.key]
        k=1 if c.key=='smol_strong' else 4
        candidates=survivors(masks,k)
        assert len(candidates)=={'smol_strong':32,'smol_adam':33,'pythia_strong':0}[c.key]
        print('start',c.key,k,len(candidates),flush=True)
        for ix,p in enumerate(candidates):
            loc=1
            order=[4,8]+[j for j in range(16) if j not in (4,8)]
            for within in ([0] if k==1 else [1,0]):
                for q in order:
                    loc=test(c,Z,p,q,within)
                    if not loc:break
                if not loc:break
            H.append(dict(model=c.key,d=k,axes=enc(p),feasible=loc,witness='' if loc else q,
                        restricted='' if loc else within))
            if ix%8==0:print(ix,p,loc,q,flush=True)
        if k==1:
            # Try short explicit constructions after the single count tests.
            for p in [(0,35)]+[(j,35) for j in range(1,35)]+[(35,j) for j in range(36,64)]:
                if any(all(m>>i&1 for i in p) for m in masks):continue
                ok=1
                for q in order:
                    if not test(c,Z,p,q,0):ok=0;break
                L.append(dict(model=c.key,axes=enc(p),ok=ok,failed='' if ok else q))
                if ok:break
        print(c.key,sum(x['feasible'] for x in H if x['model']==c.key),'survive',len(used),flush=True)
    assert used==set(certs)
    if not readback:file.write_bytes(gzip.compress(json.dumps(certs,separators=(',',':')).encode(),mtime=0))
    write('classement',H);write('conflits',W)
    if L:write('paires',L)
    print(file.stat().st_size)
if __name__=='__main__':main()
