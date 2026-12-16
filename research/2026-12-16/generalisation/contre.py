"""C173b. Stronger matched 64-history rival selected by inner leave-one-out. No external weights."""
from parite import *
def decode(D,train,u,lambdas=(.001,.01,.1,1,10,100)):
    # Unpenalized intercept through column centering. Avoid rank-deficient comparisons by regularization.
    best=(np.inf,None,None)
    for d in (1,2,3):
        F=D[:,:{1:8,2:29,3:64}[d]][:,1:]
        M=F-F[train].mean(0)
        x=M[train];y=u[train]
        U,s,V=np.linalg.svd(x,full_matrices=False)
        for L in lambdas:
            scale=s*s/(s*s+L)
            hat=1/len(x)+(U*scale)@U.T
            residual=(y-hat@y)/(1-hat.diagonal()[:,None])
            val=np.mean(residual**2)
            if val<best[0]:
                pred=y.mean(0)+((M@V.T)*(s/(s*s+L)))@(U.T@(y-y.mean(0)))
                best=(val,pred,(d,L))
    return best
def main():
    q=[];r=[]
    degrees=np.array([i.bit_count() for i in range(128)])
    D=design(Z)[:,np.argsort(degrees,kind='stable')]
    for name in ['pythia','smol']:
        for opt,y,x,v,t,meta in load(name):
            u=v[np.argsort(code(y))]
            parity=Z.prod(1)>0
            rng=np.random.default_rng(173)
            for i,f in enumerate([parity]+[rng.permutation(parity) for _ in range(50)]):
                hits=0;z=[]
                for tr in (f,~f):
                    _,p,pick=decode(D,tr,u)
                    hits+=sum(nearest(u[~tr],p)==np.where(~tr)[0])
                    z.append(str(pick[0])+'@'+str(pick[1]))
                r.append(dict(model=name,mode=opt,index=i,exact=hits,first=z[0],second=z[1]))
            scores=np.array([a['exact'] for a in r[-50:]])
            q.append(dict(model=name,mode=opt,parity=r[-51]['exact'],mean=scores.mean(),median=np.median(scores),maximum=scores.max()))
    write('contre',q);write('contre_detail',r);print(q)
if __name__=='__main__':main()
