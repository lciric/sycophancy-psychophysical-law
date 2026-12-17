"""C211. Exact critical noise for the assignment of *raw* target rows."""
from polar import *
from fractions import Fraction as Rat
UNIT=1<<19
SCALE=1<<26
def graph(A,B):
    A=np.asarray(A,dtype=np.int64);B=np.asarray(B,dtype=np.int64)
    assert max(map(int,np.max(abs(A),axis=0)))*int(np.max(abs(B)))*A.shape[1]*2 < 2**63
    v=B@A.T;g=np.diag(v)[:,None]-v
    n=np.abs(A[:,None,:]-A[None,:,:]).sum(axis=2)
    assert np.all(n[np.triu_indices(len(n),1)]>0)
    return g.tolist(),n.tolist()
def minimum(G,N):
    m=len(G)
    def ratio(c):
        J=list(zip(c,c[1:]+c[:1]))
        return Rat(sum(G[i][j] for i,j in J),sum(N[i][j] for i,j in J))
    d,e,c=min((ratio([i,j]),i,j) for i in range(m) for j in range(i))
    initial=d;best=[e,c];steps=0
    while True:
        T=[[v*d.denominator-w*d.numerator for v,w in zip(x,y)] for x,y in zip(G,N)]
        p=[0]*m;prev=[-1]*m
        for k in range(m):
            last=-1
            for i,a in enumerate(T):
                z=p[i]
                for j,t in enumerate(a):
                    if z+t<p[j]:p[j]=z+t;prev[j]=i;last=j
            if last<0:break
        if last<0:break
        q=last
        for _ in range(m):q=prev[q];assert q>=0
        C=[q];q=prev[q]
        while q!=C[0]:
            assert q!=-1 and q not in C
            C.append(q);q=prev[q]
        best=C[::-1];u=ratio(best);assert u<d;d=u;steps+=1
    assert all(G[i][j]*d.denominator-N[i][j]*d.numerator>=p[j]-p[i] for i in range(m) for j in range(m))
    assert ratio(best)==d
    return d,best,p,initial,steps
def truth_test():
    # A cycle of length three beats every two-cycle.
    g=[[0,1,7],[7,0,1],[1,7,0]]
    n=[[0,1,1],[1,0,1],[1,1,0]]
    v,c,p,d,k=minimum(g,n)
    assert v==1 and d==4 and len(c)==3
    assert minimum([[0,2],[-2,0]],[[0,1],[1,0]])[0]==0
def run(A,B,key,unit,H,W,Z):
    g,n=graph(A,B);r,C,p,initial,steps=minimum(g,n)
    assert r>0
    # Explicit simultaneous perturbation of a single table. Equality on the cycle.
    total=0
    for i,j in zip(C,C[1:]+C[:1]):
        d=list(map(int,A[i]-A[j]))
        y=[int(b)*r.denominator-sign(a)*r.numerator for a,b in zip(d,B[i])]
        total+=sum(a*b for a,b in zip(d,y))
    assert total==0
    H.append(dict(**key,integer_radius=str(r),radius=str(r/unit),value=round(float(r/unit),12),
           length=len(C),cycle=' '.join(map(str,C)),best_pair=str(initial/unit),changes=steps))
    W.extend(dict(**key,id=i,potential=v) for i,v in enumerate(p))
    Z.extend(dict(**key,id=i,values=' '.join(map(str,row))) for i,row in enumerate(A))
def main():
    truth_test()
    H=[];W=[];Z=[]
    questions=read('choix')
    for s,t in [(0,1),(1,0)]:
        u,v=banks()[s],banks()[t]
        x=np.array(u['A']);y=np.array(v['A'])
        p=np.array(u['B'])
        assert np.array_equal(np.rint(p*UNIT)/UNIT,p)
        run(Q*np.array(u['bits']),np.rint(p*UNIT).astype(np.int64),dict(task='train',s=s,t=s,panel='all'),UNIT,H,W,Z)
        plans=[('all',tuple(range(16)))]
        for selector in ('first_win','max_source'):
            rows=[r for r in questions if r['selection']==selector and int(r['side'])==s and r['hits']=='128']
            if rows:
                plans.append((selector,tuple(map(int,rows[0]['questions'].split()))))
        for name,P in plans:
            A=np.rint(polar(x[:,P],len(P))*SCALE).astype(np.int64)
            B=np.rint(y[:,P]*UNIT).astype(np.int64)
            assert np.array_equal(B/UNIT,y[:,P])
            run(A,B,dict(task='external',s=s,t=t,panel=name),UNIT,H,W,Z)
    print(H,flush=True)
    write('rayons',H);write('potentiels',W);write('tables',Z)
if __name__=='__main__':main()
