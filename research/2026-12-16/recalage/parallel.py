"""C217. Exact necessary pair conditions for any recalibrated affine explanation on the entire cube."""
from base217 import *
def graphs(X,M,delta,p,q):
    # A and B store parallel and opposite-diagonal pairs. Unordered pair indices.
    E,V=masks(len(X))
    idx={v:i for i,v in enumerate(E)}
    A=[0]*len(E);B=A.copy();R=A.copy()
    # Any equal-sum pair of predicted rows must have observed sums within 4 delta.
    limit=int(delta*4)
    if not X:raise AssertionError
    Y=[tuple(a+b for a,b in zip(X[i],X[j])) for i,j in E]
    order=sorted(range(len(X[0])),key=lambda j:max(v[j] for v in Y)-min(v[j] for v in Y),reverse=True)
    U=sorted((tuple(v[j] for j in order),i) for i,v in enumerate(Y))
    def link(C,a,b):
        C[a]|=1<<b;C[b]|=1<<a
    def pos(a,b):return idx[(a,b) if a<b else (b,a)]
    def test(a,c,d,b):
        x=ip(M,a,c,d,b);return q*signed(x)>=p*ip(M,a,c,a,c)*ip(M,d,b,d,b)
    for s,(u,i) in enumerate(U):
        a,b=E[i]
        for j in range(s+1,len(U)):
            v,f=U[j]
            if v[0]-u[0]>limit:break
            c,d=E[f]
            if c==a or c==b or d==a or d==b:continue
            for z,w in zip(u,v):
                if abs(z-w)>limit:break
            else:
                g,h,k,l=pos(a,c),pos(d,b),pos(a,d),pos(c,b)
                link(R,g,h);link(R,k,l)
                if test(a,c,d,b) and test(a,d,c,b):
                    link(A,g,h);link(A,k,l);link(B,i,f)
    return E,V,A,B,R
def prune(C,V):
    # Each edge needs a parallel continuation at every remaining row.
    n=len(C);U=(1<<n)-1
    C=[a|(1<<i) for i,a in enumerate(C)]
    track=[n]
    while True:
        keep=0
        for i in bits(U):
            m=C[i]&U
            if m.bit_count()>=len(V)//2 and all(m&v for v in V):keep|=1<<i
        if keep==U:break
        U=keep;track.append(U.bit_count())
    return U,track
def fake():
    X=[tuple(2*i-1 for i in z) for z in itertools.product([0,1],repeat=3)]
    E,V,A,B,R=graphs(X,matrix(X),F(0),1,1)
    U,_=prune(A,V)
    assert U.bit_count()==12
    assert all((sum(a!=b for a,b in zip(X[i],X[j]))==1)==bool(U&(1<<k)) for k,(i,j) in enumerate(E))
    Y=list(X);Y[0],Y[1]=Y[1],Y[0]
    assert any((sum(a!=b for a,b in zip(Y[i],Y[j]))==1)!=bool(U&(1<<k)) for k,(i,j) in enumerate(E))
def main():
    fake()
    H=[]
    for t,k,X,Z,y,r,M,P,p,q in cases():
        if t==2:continue
        E,V,A,B,R=graphs(X,M,r,p,q)
        verify(P,E,A)
        U,a=prune(A,V);W,b=prune(R,V);T,c=prune(B,V)
        true=sum(1<<j for j,(i,l) in enumerate(E) if sum(a!=b for a,b in zip(Z[i],Z[l]))==1)
        assert U&true==true and W&U==U and T.bit_count()>=32
        row=dict(model=t,face=k,raw=W.bit_count(),angles=U.bit_count(),rigid=sum((v&U).bit_count()==6 for v in V),
          antipodes=T.bit_count(),iterations=string(a),fixed=int(U==true))
        H.append(row);print(*row.values(),flush=True)
    emit('parallel',H)
if __name__=='__main__':main()
