"""C188. Integer counterexample, small constructive witnesses, and star decoder."""
from reconstruction import *
from itertools import permutations
def det(A):
    if len(A)==1:return int(A[0][0])
    return sum((-1)**i*int(x)*det(np.delete(A[1:],i,axis=1)) for i,x in enumerate(A[0]))
def counterexample():
    Y=np.array([[-1,-1,-1],[1,1,-1],[1,-1,1],[-1,1,1]],dtype=np.int64)
    Z=Y.copy();Z[3,1]=-1
    u=np.array([-1,1,1]);D=np.diag([1,0,1])
    K2=2*D+np.outer(u,u);L2=2*D+2*np.outer(u,u)
    assert np.array_equal(Y@K2,u+Z@L2)
    for R,V in [(Y,K2),(Z,L2)]:
        assert all(det(V[:i,:i])>0 for i in [1,2,3])
        assert det(np.c_[np.ones(4,dtype=np.int64),R])!=0
    assert not np.array_equal(Y,Z)
    print('Exact double history, determinants',det(K2),det(L2))
def positive_error(B):
    S=(B+B.T)/2
    v=np.linalg.eigvalsh(S)
    return np.sqrt(np.linalg.norm(B-S)**2+np.minimum(v,0)@np.minimum(v,0))/max(np.linalg.norm(B),1.e-30)
def star(M):
    n,p=M.shape;assert n==p+1
    Y=[];loss=[];align=[];ambiguity=[]
    for i in range(n):
        pos=np.flatnonzero(np.arange(n)!=i)
        B=(M[pos]-M[i])/2
        ix=assign(-abs(B));j=np.arange(p)
        diag=B[j,ix]
        o=np.where(diag>=0,1,-1)
        K=np.zeros_like(B);K[ix]=o[:,None]*B
        center=np.zeros(p,dtype=int);center[ix]=-o
        W=np.tile(center,(n,1));W[pos,ix]*=-1
        Y.append(W);loss.append(positive_error(K))
        # Check uniqueness of the signed assignment by detecting a zero-cost alternating cycle.
        V=abs(B[:,ix]);gap=np.diag(V)[:,None]-V
        ambiguity.append(bool(np.any(diag==0) or not check(gap,np.ones_like(gap),1.e-12)))
        align.append(float(abs(diag).sum()))
    result=[]
    for name,val in [('symmetry',np.array(loss)),('barycenter',np.linalg.norm(M-M.mean(0),axis=1))]:
        a,b=np.argsort(val,kind='stable')[:2]
        result.append((name,Y[a],int(a),float(val[a]),float(val[b]-val[a]),int(ambiguity[a] or abs(val[a]-val[b])<1.e-12)))
    return result
def control():
    counterexample()
    rng=np.random.default_rng(188)
    p=7;B=rng.normal(size=(p,p));K=B.T@B+np.eye(p)
    for k in range(10):
        y=rng.choice([-1,1],p)
        W=np.tile(y,(p+1,1));W[1:]*=1-2*np.eye(p,dtype=int)
        ix=rng.permutation(p+1);Y=W[ix];M=Y@K+rng.normal(size=p)
        a=star(M)[0]
        assert a[-1]==0 and a[3]<1.e-10 and np.array_equal(a[1],Y)
    print('10 exact positive controls OK')
def main():
    control();rng=np.random.default_rng(907);out=[]
    for s in ['smol','pythia']:
        a=read('new-'+s)
        for c in a['cases']:
            if c['n']!=7:continue
            R=np.array([x['train']['m'] for x in c['paths']])
            Y=np.array([x['sign'] for x in c['paths']])
            z=np.argsort(mask(Y));R=R[z];assert np.array_equal(Y[z],Z)
            for i in range(128):
                indices=rng.permutation([i]+[i^(1<<k) for k in range(7)])
                T=Z[indices]
                for ctrl in [0,1]:
                    X=R[indices]
                    if ctrl:X=X[:,::-1]
                    for name,G,center,loss,margin,tie in star(X):
                        out.append(dict(model=s,mode=c['mode'],center=i,ctrl=ctrl,rule=name,
                          exact=int(np.array_equal(G,T)),unique=int(np.array_equal(G,T) and not tie),bits=(G==T).mean(),
                          right_center=int(indices[center]==i),center_id=int(indices[center]),loss=loss,gap=margin,ambiguous=tie))
    summary=[]
    for k in sorted({(x['model'],x['mode'],x['ctrl'],x['rule']) for x in out}):
        rows=[x for x in out if (x['model'],x['mode'],x['ctrl'],x['rule'])==k]
        assert len(rows)==128
        summary.append(dict(model=k[0],mode=k[1],control=k[2],rule=k[3],n=len(rows),
             exact=sum(t['exact'] for t in rows),unique=sum(t['unique'] for t in rows),ambiguous=sum(t['ambiguous'] for t in rows),
             vertices=sum(t['right_center'] for t in rows),bits=np.mean([t['bits'] for t in rows])))
    write('etoiles',out);write('etoile_bilan',summary)
    print([(x['model'],x['mode'],x['rule'],x['exact'],x['vertices']) for x in summary if not x['control']])
if __name__=='__main__':main()
