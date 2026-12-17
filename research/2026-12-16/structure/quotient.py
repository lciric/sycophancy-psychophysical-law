"""C215. Geometry of a collapsed sum with two middle histories. No full target during decoding."""
from base215 import *
sys.path.insert(0,str(D.parent/'transport'))
from debut import np,cdist,shuffled,match,Q,I
sys.path.insert(0,str(D))
def nodes(t):
    Z,y=shuffled(t,22151)
    for i in [1,2,4,5,6]:
        for v in [0,1]:
            ix=((y>>i)&1)==v
            yield 2*i+v,Z[ix],y[ix]
def white(X,k):
    U,S,V=np.linalg.svd(X-X.mean(0),full_matrices=False)
    return U[:,:k]*math.sqrt(len(X))
def greedy(T):
    n=len(T);d=cdist(T,T,'sqeuclidean')
    z=sorted((d[i,j],i,j) for i in range(n) for j in range(i))
    seen=set();pairs=[]
    for s,i,j in z:
        if i not in seen and j not in seen:
            pairs.append((i,j));seen.update((i,j))
            if len(pairs)==16:break
    return np.array(pairs),np.array([j for j in range(n) if j not in seen])
def align(T,P,V):
    R=T[P].mean(1)
    A=cdist(R.repeat(2,axis=0),T[V],'sqeuclidean')
    return V[match(A)].reshape(-1,2)
def align_axis(T,P,V):
    R=T[P].mean(1)
    U,S,L=np.linalg.svd(R-R.mean(0),full_matrices=False)
    u=U[:,:4]*4
    v=((T[V]-R.mean(0))@L[:4].T)*(4/S[:4])
    return V[match(cdist(u.repeat(2,axis=0),v,'sqeuclidean'))].reshape(-1,2)
def origin(C):
    Z=white(C,4)
    d=cdist(Z,Z,'sqeuclidean')
    z=np.argsort(d[0])[1:5]
    codes=(d[:,z]<d[:,[0]]).astype(int)
    return np.rint(cdist(codes,codes,'hamming')*4).astype(int)
def check(P,A,y):
    K=y[P];E=y[A]
    valid=(K[:,0]^K[:,1]==9)&np.isin(K[:,0]&9,[1,8])
    good=(E[:,0]^E[:,1]==9)&np.isin(E[:,0]&9,[0,9])&(((E[:,0]^K[:,0])&118)==0)
    return int(sum(valid)),int(sum(valid&good))
def scores(X,y,t,k,mode):
    T=X if mode=='raw' else white(X,int(mode))
    P,V=greedy(T)
    first,second=check(P,align(T,P,V),y)
    _,third=check(P,align_axis(T,P,V),y)
    C=X[P].mean(1)
    pred=origin(C)
    true=np.rint(cdist(Q[y[P[:,0]]][:,[1,2,4,5,6]],Q[y[P[:,0]]][:,[1,2,4,5,6]],'hamming')*5).astype(int)
    e=np.sum((y[P[:,0]]^y[P[:,1]])[:,None]==np.array([(1<<a)|(1<<b) for a,b in itertools.combinations(range(7),2) if (a,b)!=(0,3)]),axis=0)
    return dict(model=t,face=k,mode=mode,pairs=first,groups=second,axis=third,geometry=int(first==16 and np.array_equal(true,pred)),
        recovered=int(third==16 and np.array_equal(true,pred)),lure=int(max(e)))
def fake():
    y=I[I&2==0]
    Z=np.c_[Q[y][:,[2,4,5,6]],Q[y,0]+Q[y,3]]
    z=scores(Z,y,-1,2,'5')
    assert z['pairs']==z['axis']==z['groups']==16 and z['recovered']
    y=y.copy();y[[0,1]]=y[[1,0]]
    assert scores(Z,y,-1,2,'5')['pairs']<16
def main():
    fake()
    H=[];W=[]
    for t in range(3):
        for k,X,y in nodes(t):
            for mode in ['raw','4','5','6','7','16']:
                H.append(scores(X,y,t,k,mode))
    for k,G in group(H,'model','mode').items():
        W.append(dict(zip(('model','mode'),k),n=len(G),**{a:sum(v[a] for v in G) for a in ['pairs','groups','axis','geometry','recovered','lure']},
            complete=sum(v['pairs']==16 for v in G)))
    emit('quotient',H);emit('bilan_cube',W)
    for z in W:
        if z['mode'] in ['raw','5']:print(*z.values())
if __name__=='__main__':main()
