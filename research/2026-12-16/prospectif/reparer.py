"""C181. Blind to identities of rows and intruders. Only the candidate set is supplied."""
from reconstruction import *
def paths(M,Y):
    n=len(Y);I=np.arange(n)
    v=M@Y.T
    d=np.diag(v)[:,None]-v
    nxt=np.broadcast_to(I,(n,n)).copy()
    for k in range(n):
        tmp=d[:,k,None]+d[k,None,:]
        take=tmp<d-1.e-13
        nxt[take]=np.broadcast_to(nxt[:,k,None],(n,n))[take];d=np.minimum(tmp,d)
    assert min(np.diag(d))>=-1.e-8
    for j in I:
        # The unmatched column j was used by row j. Move it along the cheapest path to the free column i.
        keep=I[I!=j]
        align=np.broadcast_to(I,(n,n)).copy()
        for i in I:
            curr=j;t=0
            while curr!=i:
                z=nxt[curr,i];align[i,z]=curr;curr=z;t+=1
                assert t<n
            assert np.array_equal(np.sort(align[i,keep]),I[I!=i])
            assert abs(v[align[i,keep],keep].sum()-(np.trace(v)-v[i,i]-d[j,i]))<1.e-7
        yield j,keep,align[:,keep]
def repair(R,Y,validate=False):
    n=len(R);p=Y.shape[1];assert R.shape==Y.shape
    ix=np.argsort(decode_bank(R,Y))
    M=R[ix];M=M-M.mean(0)
    D=np.c_[np.ones(n),Y];C=factorial(p)
    U=C[~np.isin(mask(C),mask(Y))];A=np.c_[np.ones(len(U)),U]
    size=(M**2).sum()
    assert np.linalg.matrix_rank(D)==p+1
    proper=((M-D@np.linalg.lstsq(D,M,rcond=None)[0])**2).sum()
    best=[None,None]
    for j,keep,align in paths(M,Y):
        X=D[keep];G=M[align]
        assert np.linalg.matrix_rank(X)==p+1
        H=np.linalg.inv(X.T@X)
        B=(H@X.T)@G
        err=((G-X@B)**2).sum((1,2))
        inc=M[:,None,:]-A@B
        delta=np.einsum('ijk,ijk->ij',inc,inc)
        leverage=1+(A*(A@H)).sum(1)
        full=err[:,None]+delta/leverage
        if validate:
            for i in range(n):
                vs=M[np.arange(n)!=i]@Y[keep].T
                exact=vs[np.arange(n-1),assign(-vs)].sum()
                assert np.isclose(exact,np.sum(G[i]*Y[keep]),rtol=0,atol=1.e-7)
                k=(31*i+191*j)%len(U)
                v=np.vstack((X,A[k]));r=np.vstack((G[i],M[i]))
                assert np.isclose(full[i,k],((r-v@np.linalg.lstsq(v,r,rcond=None)[0])**2).sum(),atol=1.e-9)
        for t in (0,1):
            if t==0:
                i=int(err.argmin());k=int(delta[i].argmin());v=err[i]
            else:
                i,k=np.unravel_index(full.argmin(),full.shape);v=full[i,k]
            if best[t] is None or v<best[t][0]:
                best[t]=v,int(ix[i]),int(mask(Y[j])),int(mask(U[k])),full[i,k]
    for label,record in zip(('delete','replace'),best):
        _,row,a,b,loss=record
        floor=1.e-19*max(1.e-30,size)
        score=proper/max(loss,floor) if proper>floor else 0.
        yield label,row,a,b,float(score),bool(score>=4)
def test():
    rng=np.random.default_rng(3492)
    Y=factorial(9)[rng.permutation(512)[:25]]
    assert all(not x[5] for x in list(repair(np.zeros_like(Y[:24],dtype=float),Y[:24])))
    Y0=Y[:24].copy();Y0[4]=Y[24]
    M=Y0@(np.eye(9)+.012*rng.normal(size=(9,9)))+rng.normal(size=9)
    a=rng.permutation(24);b=rng.permutation(24)
    z=list(repair(M[a],Y[b[:24]],True))
    assert a[z[1][1]]==4 and z[1][2:4]==(int(mask(Y[4])),int(mask(Y[24]))) and z[1][-1]
    print('Zero, affine, 576 assignments and 576 regression refits OK')
def detail(key,R,Y):
    rng=np.random.default_rng(720+key['seed'])
    for j in range(-1,24):
        k=24+j if j<12 else 47-j
        M=R[:24].copy()
        if j>=0:M[j]=R[k]
        a=rng.permutation(24);b=rng.permutation(24)
        W=M[a];D=Y[b]
        z=list(repair(W,D))
        z.extend((*t,None) for t in intrude(W,D) if t[0]=='projection')
        for label,row,miss,add,score,alert in z:
            local=int(j>=0 and a[row]==j)
            joint=int(local and add==mask(Y[k]))
            triple=int(joint and miss==mask(Y[j]))
            yield dict(**key,rule=label,sub=j,set='clean' if j<0 else 'first' if j<12 else 'extra',
                score=score,flagged=int(a[row]),missing_hat=miss,intruder_hat=add,correct_missing=int(j>=0 and miss==mask(Y[j])),
                actual=int(mask(Y[k])) if j>=0 else -1,localized=local,joint=joint,triple=triple,
                alert=None if alert is None else int(alert),emitted=None if alert is None else int(alert and triple))
def summary(allrows):
    fields='model mode seed rule set'.split()
    keys=sorted({tuple(x[k] for k in fields) for x in allrows})
    for key in keys:
        v=[x for x in allrows if tuple(x[k] for k in fields)==key]
        sums={k:None if v[0][k] is None else sum(x[k] for x in v) for k in 'localized joint triple alert emitted'.split()}
        yield dict(zip(fields,key))|dict(n=len(v),minimum=min(x['score'] for x in v),maximum=max(x['score'] for x in v),**sums)
def main(partial=False):
    test();r=[]
    for s in ['smol','pythia','third']:
        try:f=read('new-'+s)
        except FileNotFoundError:
            if partial:continue
            raise
        for c in f['cases']:
            if c['n']!=9 or len(c['paths'])!=36:continue
            X=np.array([p['train']['m'] for p in c['paths']])
            Y=np.array([p['sign'] for p in c['paths']])
            key=dict(model=s,mode=c['mode'],seed=c['seed'])
            r.extend(detail(key,X,Y))
    z=list(summary(r))
    write('reparation',r);write('reparation_bilan',z)
    print([(a['model'],a['mode'],a['seed'],a['joint'],a['triple'],a['alert'],a['emitted']) for a in z if a['set']=='extra' and a['rule']=='replace'])
if __name__=='__main__':main('--partial' in sys.argv)
