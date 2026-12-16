"""C199. Certify or refute pairwise optimality with unknown nonnegative spectral weights."""
from moteur import *
from scipy.optimize import linprog
from itertools import product

MULT=1000000
def radiation(M):
    # Entrywise l1 norm of the change under an exchange i,j. M is symmetric.
    i,j=np.triu_indices(len(M),1)
    return 2*abs(M[i,i]-M[j,j])+4*(np.sum(abs(M[i]-M[j]),axis=1)-abs(M[i,i]-M[i,j])-abs(M[i,j]-M[j,j]))
def field(X,target):
    n=len(X)
    U,s,V=np.linalg.svd(X-X.mean(axis=0),full_matrices=False)
    assert len(s)==16 and min(s)>0 and min(-np.diff(s))>1.e-12
    Q=fixed(project(target,7)[0]).astype('int64')
    i,j=np.triu_indices(n,1)
    A=np.rint(100000*U.T[:,:,None]*U.T[:,None,:]).astype('int64')
    G=np.stack([gains(T,Q)[i,j] for T in A],axis=1)
    E=np.stack([radiation(T)+radiation(Q)+8*n for T in A],axis=1)
    assert G.shape==E.shape and E.min()>0
    # Compare every matrix formula against a direct exchange and check the l1 bound.
    r=int(np.argmax(np.abs(G).max(axis=1)))
    order=np.arange(n);order[i[r]],order[j[r]]=order[j[r]],order[i[r]]
    H=Q[order][:,order]-Q
    assert np.array_equal((A*H).sum(axis=(1,2)),G[r])
    assert np.sum(abs(H))==radiation(Q)[r]
    return G,E,np.c_[i,j]

def face(G,E,ordered):
    return (np.cumsum(G,axis=1),np.cumsum(E,axis=1)) if ordered else (G,E)
def solve_game(G,E):
    # A convex combination of rows with all entries >0 refutes all weights.
    # A convex combination of columns with all entries <=0 makes the necessary test feasible.
    k=G.shape[1];m=len(G)
    a=G/1.e10
    fit=linprog(np.r_[np.zeros(k),1],A_ub=np.c_[a,-np.ones(m)],b_ub=np.zeros(m),
                A_eq=np.r_[np.ones(k),0][None,:],b_eq=[1],bounds=[(0,None)]*k+[(None,None)],method='highs')
    assert fit.success
    return -fit.ineqlin.marginals,fit.x[:k]
def exact(G,weights):
    # Python integers also when pooling thousands of inequalities.
    j=np.flatnonzero(weights)
    assert len(j) and np.min(weights)>=0
    return np.array([sum(int(weights[k])*int(v) for k,v in zip(j,col)) for col in G[j].T],dtype=object)
def decide(G,E):
    q,p=solve_game(G,E)
    def score(w):
        p0=exact(G,w);e=exact(E,w);return min(p0),min(p0-e)
    def check(v):
        u=exact(G.T,v);r=exact(E.T,v);return -max(u),-max(u+r)
    W=np.rint(q*MULT).astype('int64');V=np.rint(p*MULT).astype('int64')
    x,x1=score(W);y,y1=check(V)
    assert not (x>0 and y>=0)
    if x>0:
        state='excluded';coeff=W;raw=x;safe=x1
        if safe<=0:
            z,_=solve_game(G-E,E)
            Z=np.rint(z*MULT).astype('int64')
            a,b=score(Z)
            if b>safe and a>0:coeff=Z;raw=a;safe=b
    elif y>=0:
        state='feasible';coeff=V;raw=y;safe=y1
        if safe<=0:
            _,z=solve_game(G+E,E)
            Z=np.rint(z*MULT).astype('int64')
            a,b=check(Z)
            if b>safe and a>=0:coeff=Z;raw=a;safe=b
    else:
        state='open';coeff=V;raw=y;safe=y1
    return dict(state=state,count=int(np.count_nonzero(coeff)),margin=raw,reserve=safe,stable=int(safe>0),
                weights=' '.join(str(i)+'='+str(coeff[i]) for i in np.flatnonzero(coeff)))

def toys():
    # Two swaps defeat every mixture although neither swap does so alone.
    G=np.array([[3,-1],[-1,3]],dtype='int64')*10**8
    for M,expected in [(G,'excluded'),(-G,'feasible')]:
        assert decide(M,np.zeros_like(M))['state']==expected
    C=np.array([[-2,5],[1,-1]],dtype='int64')*10**8
    assert decide(C,np.zeros_like(C))['state']=='excluded'

def main(out):
    toys()
    R=[];W=[];groups={}
    for key,X,Y,t,target,old in data199():
        if key['kind']!='intact':continue
        G,E,pairs=field(X,target)
        for ordered in (0,1):
            d=decide(*face(G,E,ordered))
            R.append(dict(**key,ordered=ordered,**d))
        if not key['selected']:
            groups.setdefault((key['model'],key['mode']),[]).append((G,E))
        if len(R)%64==0:print(len(R)//2,'banks',flush=True)
    for (m,c),entries in groups.items():
        G,E=[np.vstack(x) for x in zip(*entries)]
        for ordered in (0,1):
            r=decide(*face(G,E,ordered))
            W.append(dict(model=m,mode=c,ordered=ordered,exchanges=len(G),**r))
            print(m,c,ordered,r['state'],r['stable'],r['count'],flush=True)
    write('dualite',R,out);write('commun',W,out)
if __name__=='__main__':replay199(main,['dualite','commun'])
