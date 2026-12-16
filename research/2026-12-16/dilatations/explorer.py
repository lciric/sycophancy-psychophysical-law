"""Search simple cycle prefixes after shifting each adverse cut. Exploratory, limited node count."""
from potentiels import *
def walk(A,Y,K,cap=30000):
    B,I,M=price(A,Y,'common',K)
    L,D=events(A,Y,'common')
    G=np.array(score(A,Y))*K.denominator
    Z=(D[I]+M[:,:,None]-M[:,None,:])*(np.diff(L)[I]*(K.numerator-K.denominator))[:,None,None]
    z=Z.transpose(1,2,0)
    q=linear_sum_assignment(B)[1]
    # Choose a good potential by shortest paths in the residual assignment graph.
    D=B[:,q]-B[np.arange(len(q)),q,None]
    p=np.zeros(len(q),dtype=np.int64)
    for _ in range(len(q)):p=np.minimum(p,np.min(p[:,None]+D,axis=0))
    h=p[np.argsort(q)]
    B=B+h[:,None]-h[None,:];G=G+h[:,None]-h[None,:]
    neg=sorted((int(B[i,j]),i,j) for i in range(len(B)) for j in range(len(B)) if B[i,j]<0)
    assert int(np.max(abs(G)))*36+int(np.max(abs(Z)))*36*len(I)<2**62
    print('negative',len(neg),neg[:4])
    print('worst',np.min(B),np.median(B))
    count=0;cycles=set()
    def visit(a,g,w,open_set):
        nonlocal count
        count+=1
        if count>cap:raise OverflowError()
        i=a[-1]
        new=g+G[i]+np.minimum(0,z[i]+w).sum(axis=1)
        if len(a)>1 and new[a[0]]<=0:
            b=tuple(a[a.index(min(a)):]+a[:a.index(min(a))])
            if b not in cycles and bounds(A,Y,b,'common')<=K:cycles.add(b)
        for j0 in np.where(new<=0)[0]:
            j=int(j0)
            if j in open_set:visit(a+[j],g+G[i,j],w+z[i,j],open_set-{j})
    try:
        for i in range(len(B)):visit([i],0,np.zeros(len(I),dtype='int64'),set(range(len(B)))-{i})
    except OverflowError:
        print('limit',count,len(cycles),sorted(cycles)[:3])
        return
    print(count,len(cycles),sorted(cycles)[:8])
    return count,sorted(cycles)
def main():
    dataset={k:(*dyadic(X),Y) for k,X,Y in samples()}
    for k in ('smol_adam_83_36','smol_adam_31_36','third_adam_31_36','third_adam_83_36'):
        A,d,Y=dataset[k]
        print(k)
        walk(A,Y,Q(100))
if __name__=='__main__':main()
