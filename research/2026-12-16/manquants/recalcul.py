"""C212. Change one source association before SVD, after SVD, or on target."""
from base212 import *
def main():
    H=[]
    for s,t in [(0,1),(1,0)]:
        X,Y,y=inputs(s,t,212)
        Y=Y[np.argsort(y)]
        B,C=(np.array(banks()[k]['B']) for k in (s,t))
        A=polar(X,16);P=polar(Y,16)
        for i in I:
            swap=lambda M,N:np.where((I==i)[:,None],N,M)
            # Replace a full source row, preserving its training-test association.
            u=calibrate(swap(B,C),banks()[s]['bits'])
            Z=swap(X,Y)
            for tag,F,G in [('pre',polar(Z,16),Y),('end_to_end',polar(Z[np.argsort(u)],16),Y),
                            ('post',swap(A,P),Y),('target',A,swap(Y,X))]:
                z=assign212(G@F.T)
                H.append(dict(s=s,t=t,j=i,method=tag,train_errors=int(sum(u!=I)),errors=int(sum(z!=I)),
                              unchanged_errors=int(sum((z!=I)&(I!=i)))))
    emit('recalcul',H)
    for k,G in group(H,'s','method').items():print(k,sum(r['errors']>0 for r in G),sum(r['errors'] for r in G),sum(r['train_errors']>0 for r in G))
if __name__=='__main__':main()
