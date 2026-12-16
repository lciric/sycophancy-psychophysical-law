"""C198. Conditional single-bit decoding, with a second full search on an unwhitened catalogue."""
from essai import *

def proposed(X,Y):
    n=len(X)
    # The projector is on the anonymous measurements. On the other side use the
    # normalized centred Gram matrix of seven binary features plus intercept.
    W=Y-Y.mean(axis=0)
    B=W@W.T/n+1/n
    A=project(X,7)[0]
    v=linear_sum_assignment(distances(signatures(A),signatures(B)))[1]
    z,_=polish(A,B,v)
    return solve(np.rint(A*100000).astype('int64'),np.rint(B*100000).astype('int64'),z)

def diagnose(X,Z):
    # Rows of Z are already paired with X. z[i,j] is ±1. No ground truth received.
    n=len(X)
    D=np.eye(n)-project(X,7)[0]
    d=D.diagonal()
    assert min(d)>1e-8
    C=D/np.sqrt(np.outer(d,d))
    np.fill_diagonal(C,0)
    radius=1-np.max(abs(C))
    H=D@Z
    E=H/d[:,None]
    R0=np.max(abs(E))
    # Each candidate's required maximum absolute leave-out residual is computed exactly up to floating error.
    # Columns other than the flipped column remain unchanged.
    colmax=np.max(abs(E),axis=0)
    q=np.array([max(np.delete(colmax,j)) for j in range(7)])
    # i enumerates the flipped row. k enumerates measured residuals.
    cost=np.maximum(np.max(abs(E[None,:,:]-2*(D.T[ :, :,None]/d[None,:,None])*Z[:,None,:]),axis=1),q[None,:])
    gain=4*(Z*H-d[:,None])
    mask=np.ones(Z.shape,dtype=bool)
    # Flipping a bit to produce a duplicate catalogue row is disallowed.
    a,b=np.where((Z@Z.T)==5)
    if len(a):mask[a,np.argmax(Z[a]!=Z[b],axis=1)]=False
    gain[~mask]=-np.inf
    cost[~mask]=np.inf
    i,j=np.unravel_index(gain.argmax(),gain.shape)
    W=Z.copy()
    if gain[i,j]>1e-10:W[i,j]*=-1
    assert abs(np.sum(H**2)-np.sum((D@W)**2)-max(0,gain[i,j]))<1e-7
    vec=np.r_[R0,cost.ravel()]
    a,b=np.argsort(vec,kind='stable')[:2]
    F=Z.copy()
    if a>0:
        k,l=np.unravel_index(a-1,cost.shape)
        F[k,l]*=-1
    assert abs(vec[a]-np.max(abs((D@F)/d[:,None])))<1e-8
    assert vec[a]+vec[b]>=2*radius-1e-7
    return dict(max_original=R0,radius=radius,best_max=vec[a],second=vec[b],gain=gain[i,j],
                inside=int(vec[a]<radius-1e-8),unique_one=int(vec[a]<1-1e-8 and vec[b]>1+1e-8),
                separation=vec[b]-vec[a],modified_l2=int(gain[i,j]>1e-10),modified_max=int(a>0)),W,F,D

def toys():
    rng=np.random.default_rng(19801)
    Z=cube(7)[rng.permutation(128)[:36]]
    X=Z@rng.normal(size=(7,16))+rng.normal(size=16)
    a,_,_,D=diagnose(X,Z)
    assert a['inside'] and not a['modified_max'] and not a['modified_l2']
    tests=0
    for i in range(len(Z)):
        for j in allowed(Z,i):
            W=Z.copy();W[i,j]*=-1
            r,V,F,_=diagnose(X,W)
            assert np.array_equal(V,Z) and np.array_equal(F,Z) and r['inside']
            tests+=1
    # The predictor can be perfect for a falsely named entire catalogue column.
    G=Z.copy();G[:,2]*=-1
    r,V,F,_=diagnose(X,G)
    assert r['inside'] and np.array_equal(V,G) and np.array_equal(F,G)
    print('simulated one-bit repairs',tests,'plus undetectable change of convention',flush=True)

def main(out):
    toys()
    rows=[];matches=[]
    for key,U,Z,C,truth,h0 in grids():
        F,i,j=alter(Z,key['n'],key['subset'])
        for label,X,Y in [('intact',U,Z),('scrambled',C,Z),('bit',U,F)]:
            candidates={'whitened':fit(X,Y)[1],'binary':proposed(X,Y)}
            for objective,t in candidates.items():
                m,G,J,D=diagnose(X,Y[t])
                matches.append(dict(**key,kind=label,objective=objective,permutation=" ".join(map(str,t))))
                target=Z[truth]
                def hits(T):return int(np.all(T==target,axis=1).sum())
                true_required=np.max(abs((D@target)/D.diagonal()[:,None]))
                row=dict(**key,kind=label,objective=objective,starts=3*len(Y)+1,**m,
                   indices=int(sum(t==truth)),hits=hits(Y[t]),l2=hits(G),linf=hits(J),true_required=true_required)
                if m['inside'] and true_required<m['radius'] and np.all(t==truth):
                    assert row['linf']==len(Y)
                rows.append(row)
            # Known assignment bound. Diagnostic only.
            m,G,J,D=diagnose(X,Y[truth])
            rows.append(dict(**key,kind=label,objective='oracle',starts=0,**m,indices=len(Y),hits=hits(Y[truth]),
                             l2=hits(G),linf=hits(J),true_required=true_required))
        if len(rows)%144==0:print('completed',len(rows),flush=True)
    assert len(rows)==1728
    write('syndrome',rows,out)
    write('indices',matches,out)
if __name__=='__main__':replay(main,['syndrome','indices'])
