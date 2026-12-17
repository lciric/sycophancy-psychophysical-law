"""C211. Unknown missing IDs. Compare extensions of the full matching problem."""
from polar import *
from scipy.spatial.distance import cdist
def methods(A,Y):
    Y=cp(Y)
    U,L,V=np.linalg.svd(Y,full_matrices=False)
    D=Y@A.T
    penalty=((A@V.T)**2)@L
    yield 'raw_center',D
    yield 'norm',D-penalty[None,:]/2
    for k in (6,16):
        # A is unchanged for the first two rules only. In this block both sides are transformed separately.
        P=U[:,:k]@V[:k]
        yield 'two_'+str(k),-cdist(P,A,'sqeuclidean')
def main():
    H=[]
    for s,t in [(0,1),(1,0)]:
        X,x,Y,y=load_pair(s,t)
        A=polar(X,16);B=polar(X,6)
        for k,l in [('single',1),('exchange',2),('random2',2),('random8',8),('random32',32),('random64',64)]:
            if k=='single':drop=[[int(i)] for i in I]
            elif k=='exchange':drop=[[int(i),int(i^9)] for i in weak]
            else:
                rng=np.random.default_rng(4110+l)
                drop=[sorted(map(int,rng.choice(I,l,replace=False))) for _ in range(32)]
            for j,g in enumerate(drop):
                keep=~np.isin(y,g)
                truth=y[keep];W=Y[keep]
                for name,C in methods(A,W):
                    if name=='two_6':C=-cdist(polar(W,6),B,'sqeuclidean')
                    p=x[match(-C)];ok=p==truth
                    H.append(dict(s=s,t=t,kind=k,j=j,name=name,n=len(truth),rows=int(ok.sum()),
                        exact=int(ok.all()),support=int(set(truth)==set(p)),extra=int(np.isin(p,g).sum()),
                        bad_bits=int((Q[p]!=Q[truth]).sum())))
            print(s,t,k,[(name,sum(r['exact'] for r in H if r['s']==s and r['kind']==k and r['name']==name)) for name in ['raw_center','norm','two_6','two_16']],flush=True)
    write('absence',H)
    S=[]
    for (s,t,k,name),G in group(H,'s','t','kind','name').items():
        S.append(dict(s=s,t=t,kind=k,name=name,trials=len(G),min_rows=min(v['rows'] for v in G),
            **{z:sum(v[z] for v in G) for z in ('n','rows','exact','support','extra','bad_bits')}))
    write('partiel',S)
if __name__=='__main__':main()
