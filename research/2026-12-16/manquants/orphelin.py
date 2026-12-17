"""C212. Diagnostic with known labels of the OTHER pairs, no test label."""
from base212 import *
def scaffold():
    B=Q[weak][:,strong]
    A=[]
    for d in range(6):
        A.extend(np.prod(B[:,k],axis=1) for k in itertools.combinations(range(5),d))
        yield np.array(A).T.copy()
def designw(Y):
    ends=np.stack([Y[weak^1],Y[weak^8]])
    mean=ends.mean(0)
    for k,H in enumerate(scaffold()):
        if k<5:yield 'walsh'+str(k),H
    yield 'ends',np.c_[np.ones(32),mean]
    yield 'both',np.c_[np.ones(32),ends[0],ends[1]]
def reveal(Y):
    D=(Y[weak]-Y[weak^9])/2
    M=(Y[weak]+Y[weak^9])/2
    for name,B in designw(Y):
        # Linear fit of the midpoint from context, no midpoint of test used.
        for r in [0,1] if name.startswith('walsh') else [0]:
            adj=(Y[weak^1]+Y[weak^8])/2*r
            V=M-adj
            for i in range(32):
                m=np.arange(32)!=i
                fit=B@least(B[m],V[m])
                E=V[m]-fit[m];d=D[m].mean(0)
                cov=E.T@E
                for level in ['dot','inv','flat','pair','all']:
                    if level=='dot':w=d
                    else:
                        C={'inv':cov,'flat':cp(M[m]).T@cp(M[m]),'pair':cp(D[m]).T@cp(D[m]),'all':cov+cp(D[m]).T@cp(D[m])}[level]
                        w=np.linalg.solve(C+np.eye(len(d))*max(np.trace(C)*1e-6,1e-14),d)
                    # implementation checks the two possible singletons separately
                    a=(Y[weak[i]]-adj[i]-fit[i])@w
                    b=(Y[weak[i]^9]-adj[i]-fit[i])@w
                    yield dict(reg=name,adjust=r,metric=level,idx=int(weak[i]),left=int(a>0),right=int(b<0),both=int(a>0>b),order=int(a>b))
def main():
    H=[]
    for t in (0,1,2):
        Y=np.array(banks()[t]['A'])
        for key,G in group(list(reveal(Y)),'reg','adjust','metric').items():
            n,r,m=key
            H.append(dict(t=t,reg=n,adjust=r,metric=m,total=sum(z['left']+z['right'] for z in G),
                         both=sum(z['both'] for z in G),order=sum(z['order'] for z in G)))
        print(t,sorted([(r['total'],r['reg'],r['adjust'],r['metric']) for r in H if r['t']==t],reverse=True)[:6])
    emit('orphelin',H)
if __name__=='__main__':main()
