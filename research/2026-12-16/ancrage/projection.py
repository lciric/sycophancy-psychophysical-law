"""C214. Projection out of the dominant source axes before classifying a weak face."""
from question import *
def readers(X,b,Z,a):
    rows=inspect(X,b,Z,a)
    p=min(rows,key=lambda r:r['anchored'])
    k=p['k']
    M=X-X.mean(0)
    L=Q[:,[1,2,4,5,6]].T@M
    H=np.vstack([L,(Q[:,0]+Q[:,3])@M])
    F=np.linalg.svd(M,full_matrices=False)[2]
    choices=[('strong',np.linalg.svd(H,full_matrices=False)[2])]+[('pc'+str(r),F[:r]) for r in range(16)]
    if k//2 not in (0,3):return {name:(p,p) for name,_ in choices}
    g,h=sorted([k,k^6])
    U=rows[g]['q']
    ix=np.isin(U&9,[1,8])
    assert ix.sum()==32
    # Do not use the target keys. Estimate the opposing group using the first hypothesis.
    delta=((X-b)[I&9==1].mean(0)-(X-b)[I&9==8].mean(0))
    mu=(Z-a)[ix].mean(0)
    def pick(value):
        return rows[[g,h][int((value>0)!=(k%2==1))]]
    W={}
    for name,V in choices:
        u=delta-(delta@V.T)@V
        W[name]=pick(mu@u),pick(-mu@u)
    return W
def main():
    H=[]
    for col in [-1,0,3,7]:
        extra=[0,3] if col==7 else ([col] if col>=0 else [])
        for s,t in [(0,1),(1,0),(0,2),(1,2),(2,0),(2,1)]:
            X,b,Y,a,y,ncal,_=imported(s,t,extra)
            for k,face in faces():
                ix=np.isin(y,face);truth=y[ix]
                for name,(u,v) in readers(X,b,Y[ix],a).items():
                    H.append(dict(col=col,s=s,t=t,k=k,method=name,exact=int(np.array_equal(u['q'],truth)),
                        right=int(k==u['k']),count=int(sum(u['q']==truth)),flip=int(np.array_equal(v['q'],truth))))
    W=[]
    for k,G in group(H,'col','s','t','method').items():
        W.append(dict(zip(('col','s','t','method'),k),n=len(G),**{u:sum(r[u] for r in G) for u in ['right','count','exact','flip']}))
    emit('projection',W)
    for k,G in group([r for r in W if 2 not in (r['s'],r['t'])],'col','method').items():
        if sum(r['exact'] for r in G)==28 or k[1] in ('pc6','strong'):print(k,[(r['exact'],r['flip']) for r in G])
if __name__=='__main__':main()
