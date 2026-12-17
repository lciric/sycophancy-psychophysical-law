"""C215. Quotient coordinates via the balanced binary directions of the estimated center space."""
from quotient import *
@lru_cache(None)
def candidate():
    A=-np.ones((math.comb(15,7),16))
    for k,j in enumerate(itertools.combinations(range(1,16),7)):A[k,[0]+list(j)]=1
    assert np.all(A.sum(1)==0)
    return A
def binary(C):
    B=white(C,4)/4
    V=candidate()
    loss=16-((V@B)**2).sum(1)
    J=[]
    for i in np.argsort(loss,kind='stable'):
        Z=V[J+[i]].T
        if len(set(map(tuple,Z)))==2**Z.shape[1] and np.count_nonzero((Z[:,[-1]]*Z[:,:-1]).sum(0))==0:
            # Require equal multiplicity of every observed binary code at each stage.
            if len(set(Counter(map(tuple,Z)).values()))==1:J.append(i)
        if len(J)==4:break
    assert len(J)==4
    return V[J].T
def decode(X):
    T=white(X,5);P,V=greedy(T)
    C=T[P].mean(1);mu=C.mean(0)
    Z=binary(C)
    U,S,W=np.linalg.svd(C-mu,full_matrices=False)
    A=(T[V]-mu)@W[-1];order=np.argsort(A)
    B=[V[order[:16]],V[order[16:]]]
    L=W[:4].T@((U[:,:4].T@Z)/S[:4,None])
    a=(T[V]-mu)@L
    covered=V[match(-Z.repeat(2,axis=0)@a.T)].reshape(-1,2)
    split=np.array([v[match(-Z@((T[v]-mu)@L).T)] for v in B]).T
    direct=np.array([v[match(-C@T[v].T)] for v in B]).T
    plain=align(T,P,V)
    def orient(Y):
        u=(T[Y]-mu)@W[-1]
        return np.take_along_axis(Y,np.argsort(u,axis=1),axis=1)
    return P,V,Z,{'free':orient(covered),'split':split,'cos':direct,'plain':orient(plain)}
def evaluate(X,y):
    P,V,Z,labels=decode(X)
    truth=Q[y[P[:,0]]][:,[1,2,4,5,6]]
    U=np.rint(cdist(truth,truth,'hamming')*5)
    G=np.rint(cdist(Z,Z,'hamming')*4)
    B=[]
    for name,A in labels.items():
        first,second=check(P,A,y)
        d=int(max(sum((y[A[:,0]]&9)==z) for z in [0,9]))
        exact=int(d==16 and first==16 and second==16 and np.array_equal(U,G))
        B.append(dict(method=name,pairs=first,groups=second,geometry=int(np.array_equal(U,G)),side=d,complete=exact))
    return B
def main():
    H=[];W=[];L=[]
    y=I[I&2==0];Z=np.c_[Q[y][:,[2,4,5,6]],Q[y,0]+Q[y,3]]
    sanity=evaluate(Z,y)
    assert all(r['complete'] for r in sanity),sanity
    for t in range(3):
        for k,X,y in nodes(t):
            records=evaluate(X,y);other=evaluate(X[::-1],y[::-1])
            for a,b in zip(records,other):
                H.append(dict(model=t,face=k,**a,reversed=b['complete']))
            P,V,Z,T=decode(X);A=T['split']
            # Predicted group order is arbitrary. Keys enter only at scoring.
            for i,(p,a,z) in enumerate(zip(P,A,Z)):
                L.append(dict(model=t,face=k,group=i,binary=''.join(str(int(u>0)) for u in z),low=y[a[0]],
                              mid1=y[p[0]],mid2=y[p[1]],high=y[a[1]]))
    for k,G in group(H,'model','method').items():
        W.append(dict(zip(('model','method'),k),n=len(G),**{u:sum(r[u] for r in G) for u in ['pairs','groups','geometry','side','complete','reversed']}))
    emit('binaire',H);emit('resultat',W);emit('groupes',L)
    for r in W:print(*r.values())
if __name__=='__main__':main()
