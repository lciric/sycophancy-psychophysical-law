"""C199. New catalogue and corruption draws. Reuses all 128 histories."""
from bilan import *
def banks():
    histories=[]
    for m in ['smol','pythia']:
        for c in read(m)['cases']:
            if c['n']==7:
                Y=np.array([p['sign'] for p in c['paths']])
                assert np.array_equal(Y,cube(7))
                X=np.array([p['test']['m'] for p in c['paths']])
                histories.append((m,c['mode'],X))
    assert len(histories)==3
    for j in range(14):
        s=199000+j
        for n in (24,36):
            ids=np.random.default_rng(s).permutation(128)[:n]
            assert all(set(ix)!=set(ids) for _,_,ix,_ in plans(n))
            b=j%7
            options=[k for k,u in enumerate(ids) if (u^(1<<b)) not in ids]
            i=int(np.random.default_rng([s,n,911]).choice(options))
            Z=cube(7)[ids]
            F=Z.copy();F[i,b]*=-1
            assert len(np.unique(F,axis=0))==n
            for m,mode,values in histories:
                rng=np.random.default_rng([s,199,n])
                p=rng.permutation(n);q=rng.permutation(n)
                X=values[ids][p][:,rng.permutation(16)]*rng.choice([-1,1],16)
                C=np.column_stack([rng.permutation(x) for x in X.T])
                truth=np.argsort(q)[p];labels=Z[p]
                for kind,U,G in [('intact',X,Z[q]),('bit',X,F[q]),('scrambled',C,Z[q])]:
                    key=dict(model=m,mode=mode,n=n,seed=s,kind=kind,bit=b,altered_index=int(np.argsort(q)[i]))
                    yield key,U,G,truth,labels

def measure(key,U,G,t,labels,pre=None):
    M,r=projections(U)
    assert r==16
    Q=project(G,7)[0]
    for k,tag in enumerate(('seven','six','spread')):
        if pre is None:
            v,stats=find(M[tag],Q)
        else:
            row=pre[k]
            assert all(str(y)==row[u] for u,y in key.items()) and tag==row['arm']
            v=np.fromstring(row['permutation'],sep=' ',dtype=int)
            assert sorted(v)==list(range(len(t)))
            assert gains(fixed(M[tag]),fixed(Q[v][:,v])).max()==0
        T=G[v]
        rec,A=repair(M['six'],T)
        H=A if rec['ratio']>4 else T
        def hits(Z):return int(np.all(Z==labels,axis=1).sum())
        before=hits(T);after=hits(H)
        yield dict(**key,arm=tag,indices=int(np.sum(v==t)),starts=3*len(t)+1,
            matches=before,exact=int(before==len(t)),located=int(key['kind']=='bit' and v[rec['suspect']]==key['altered_index']),
            corrected=rec['change'] if rec['ratio']>4 else -1,after=after,restored=int(after==len(t)),
            damage=int(after<before==len(t)),permutation=' '.join(map(str,v)))
def main(out):
    rows=[];stats=[]
    pre=table('extension') if '--audit' in sys.argv else None
    for j,(key,U,G,t,labels) in enumerate(banks()):
        rows+=list(measure(key,U,G,t,labels,pre[3*j:3*j+3] if pre else None))
        if (j+1)%36==0:print('inputs',j+1,flush=True)
    assert len(rows)==756
    for key,R in groups(rows,('model','mode','n','kind','arm')):
        assert len(R)==14 and Counter(r['bit'] for r in R)==Counter({i:2 for i in range(7)})
        stats.append(dict(**key,count=len(R),**{k:sum(r[k] for r in R) for k in ('exact','matches','located','restored','after','damage')},
                      by_bit=' '.join(str(sum(r['restored'] for r in R if r['bit']==i)) for i in range(7))))
    write('extension',rows,out);write('extension_bilan',stats,out)
    for r in stats:
        if r['arm']=='spread':print(r['model'],r['mode'],r['n'],r['kind'],r['exact'],r['restored'])
if __name__=='__main__':
    if '--audit' in sys.argv:sys.argv.append('--check')
    replay199(main,['extension','extension_bilan'])
