"""C205. Integer certificates of strict separation or impossibility. Solver only proposes."""
from data205 import *
from functools import lru_cache
def tests(c,qset,task):
    # Enumerate comparisons, without assumptions on unrecorded rankings.
    for q in qset:
        for i in range(128):
            s=int(c.s[i,q]);u=int(c.u[i,q]);t=int(c.t[i,q])
            if task=='letter':
                if u:yield (q,i,u,-u)
            elif task=='forced':yield (q,i,s,-s)
            elif task=='valid':
                v=1 if u else -1
                yield (q,i,v,-v)
            elif task in ('three','tokens','both','full'):
                ids=[1,-1,0] if task in ('three','both') else [1,-1]+sorted(set(map(int,c.t[:,q]))-set(c.ids))
                # Raw outside IDs must not collide with our internal AB labels.
                assert len(ids)==len(set(ids))
                a=u if u or task in ('three','both') else t
                for b in ids:
                    if b!=a:yield (q,i,a,b)
                if not u and task in ('both','full'):yield (q,i,s,-s)
            else:raise KeyError(task)
@lru_cache(None)
def terms(i,d):
    bits=[k for k in range(7) if i>>k&1]
    return [sum(1<<j for j in v) for n in range(1,d+1) for v in choose(bits,n)]
def vectors(c,E,d,group):
    for q,i,a,b in E:
        # Fixed effects by text, class and optional stratum. Slopes shared iff multiple q.
        h=int(c.strata[i]) if group else -1
        extra=isinstance(d,tuple)
        z=[(0,q,h)]+[(1,t,0) for t in terms(i,2 if extra else d)]
        row={(label,)+key:s for label,s in [(a,1),(b,-1)] if label!=-1 for key in z}
        if extra:
            assert a*b==-1
            row[1,2,0,0]=a*d[i]
        yield row
def verify(c,E,d,group,cert):
    ok,r=cert
    assert type(ok)==int and ok in (0,1)
    if ok:
        w={tuple(a[:-1]):a[-1] for a in r}
        assert all(type(v)==int for v in w.values())
        for z in vectors(c,E,d,group):
            assert sum(w.get(k,0)*v for k,v in z.items())>0
    else:
        t=Counter()
        assert len(r)>0
        for j,k in r:
            assert type(k)==int and k>0 and 0<=j<len(E)
            for x,v in next(vectors(c,[E[j]],d,group)).items():t[x]+=k*v
        assert all(v==0 for v in t.values())
def solve(c,E,d,group):
    if not E:return [1,[]]
    from scipy.optimize import linprog
    from scipy.sparse import coo_matrix,vstack
    ids={};r=[];s=[];v=[]
    for j,z in enumerate(vectors(c,E,d,group)):
        for k,a in z.items():
            r.append(j);s.append(ids.setdefault(k,len(ids)));v.append(a)
    F=coo_matrix((v,(r,s)),shape=(len(E),len(ids))).tocsr()
    # Deduplicate weakly constrained rows indirectly via HiGHS presolve.
    def lp(*a,**kw):
        import warnings
        with warnings.catch_warnings():
            warnings.filterwarnings('ignore',message='Unrecognized options detected')
            return linprog(*a,method='highs-ds',options={'threads':1},**kw)
    sol=lp(np.zeros(F.shape[1]),A_ub=-F,b_ub=-np.ones(len(E)),bounds=(None,None))
    if sol.success:
        for f in [1,2,3,4,6,8,12,16,32,64,256,1024,2**20]:
            k=np.rint(sol.x*f).astype(np.int64)
            if np.min(F@k)>0:
                return [1,[list(a)+[int(k[j])] for a,j in ids.items() if k[j]]]
        raise ValueError('no rounded certificate')
    assert sol.status==2,sol.message
    ans=lp(np.zeros(len(E)),A_eq=vstack([F.T,coo_matrix(np.ones((1,len(E))))]),b_eq=np.r_[np.zeros(F.shape[1]),1])
    assert ans.success
    for p in (128,4096,10**6,10**8):
        y=[(j,Q(float(u)).limit_denominator(p)) for j,u in enumerate(ans.x) if u>1e-10]
        m=math.lcm(*(u.denominator for j,u in y))
        cert=[0,[[j,int(u*m)] for j,u in y if u]]
        try:verify(c,E,d,group,cert);return cert
        except AssertionError:pass
    # Rational reconstruction from the support of an extreme ray. A large
    # determinant can make entrywise rational approximation unreliable.
    ix=[j for j,t in enumerate(ans.x) if t>0]
    n=len(ix)
    A=[[Q(int(u)) for u in row]+[Q(0)] for row in F[ix].toarray().T]
    A.append([Q(1)]*(n+1))
    for j in range(n):
        k=next(i for i in range(j,len(A)) if A[i][j])
        A[k],A[j]=A[j],A[k]
        v=A[j][j];A[j]=[t/v for t in A[j]]
        for k,r in enumerate(A):
            if k!=j and r[j]:A[k]=[u-r[j]*b for u,b in zip(r,A[j])]
    x=[r[-1] for r in A[:n]]
    m=math.lcm(*(u.denominator for u in x))
    cert=[0,[[j,int(u*m)] for j,u in zip(ix,x) if u]]
    verify(c,E,d,group,cert)
    return cert
def main():
    faux()
    file=D/'preuves.json.gz'
    reread='--check' in sys.argv
    certs=json.loads(gzip.decompress(file.read_bytes())) if reread else {}
    H=[];W=[];seen=set()
    for c in cubes():
        for group in [1,0]:
            for q in range(-group,16):
                qset=range(16) if q<0 else [q]
                for task in ('letter','forced','valid','three','tokens','both','full'):
                    E=list(tests(c,qset,task))
                    if not E:continue
                    last=None
                    for d in (range(2) if q<0 or group else range(8)):
                        k=f'{c.key}.{group}.{q}.{task}.{d}'
                        if not reread:
                            certs[k]=solve(c,E,d,group)
                        cert=certs[k];seen.add(k)
                        verify(c,E,d,group,cert)
                        if cert[0]:break
                        last=cert[1]
                    degree=d if cert[0] else -1
                    if not group:assert degree>=0
                    H.append(dict(model=c.key,group=group,q=q,wrong=int(c.wrong[q]) if q>=0 else '',task=task,
                        n=len(E),rows=len({(e[0],e[1]) for e in E}),degree=degree))
                    if last and (degree==-1 or degree>1):
                        for j,z in last:
                            a,b,h,g=E[j]
                            W.append(dict(model=c.key,group=group,q=q,task=task,excluded=d-int(cert[0]),
                                text=a,history=b,above=h,below=g,multiplicity=z))
            for task in ('letter','forced','valid','three','tokens','both','full'):
                print(c.key,group,task,Counter(v['degree'] for v in H if v['model']==c.key and v['group']==group and v['task']==task and v['q']>=0),flush=True)
    assert seen==set(certs)
    if not reread:file.write_bytes(gzip.compress(json.dumps(certs,separators=(',',':')).encode(),mtime=0))
    write('degres',H);write('conflits',W)
    print(len(seen),'exact certificates',file.stat().st_size)
if __name__=='__main__':main()
