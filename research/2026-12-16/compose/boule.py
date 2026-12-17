"""C213. Certify the full inradius with rationals, using only the standard library."""
from commun213 import *
sys.path.insert(0,str(D.parent/'manquants'))
from verifier import scaled,dot,norm,sub
sys.path.insert(0,str(D))
def bank():
    V,L=scaled()
    g=[int(i&37).bit_count()%2 for i in range(128)]
    # Restore a common unit for SmolLM2, excluding Pythia from scaling.
    B=[sub(V[g[i]][i],V[g[i^9]][i^9]) for i in range(128) if i&9==1]
    return B,L
def solve213(A,y):
    # Fraction-free forward elimination with a common scaling of RHS.
    n=len(y);M=math.lcm(*(F(z).denominator for z in y))
    H=[list(map(int,r))+[int(t*M)] for r,t in zip(A,y)]
    prev=1
    for i in range(n):
        pos=next(j for j in range(i,n) if H[j][i])
        H[i],H[pos]=H[pos],H[i]
        p=H[i][i]
        for j in range(i+1,n):
            u=H[j][i]
            for k in range(i+1,n+1):
                v=H[j][k]*p-u*H[i][k]
                assert v%prev==0
                H[j][k]=v//prev
        prev=p
    t=[F(0)]*n
    for i in range(n-1,-1,-1):
        t[i]=(F(H[i][-1],M)-dot(H[i][i+1:n],t[i+1:]))/H[i][i]
    assert all(dot(q,t)==w for q,w in zip(A,y))
    return t
def verify(B,L,H):
    def active(v):
        ix=list(map(int,v['active'].split()))
        assert len(set(ix))==len(ix)==16
        return [B[i] for i in ix]
    def vertex(z):
        u=solve213(active(z),[1]*16)
        assert max(dot(v,u) for v in B)==1
        return u
    def support(z,w):
        t=solve213(list(zip(*active(z))),w)
        assert min(t)>=0
        return sum(t)
    Z=[z for z in H if z['kind']=='vertex']
    assert len(Z)==1
    best=vertex(Z[0]);bound=norm(best)
    last=[None]*32
    for z in H:
        if z['kind']!='axis':continue
        i=int(z['mask']);w=[0]*16;w[i//2]=2*(i%2)-1
        assert last[i] is None
        last[i]=support(z,w)
        assert last[i]>0 and dot(w,vertex(z))==last[i]
    lower=[-x for x in last[::2]];upper=last[1::2]
    a=[(u+l)/(u-l) for l,u in zip(lower,upper)]
    c=[-2*u*l/(u-l) for l,u in zip(lower,upper)]
    for i in range(16):
        for v in (lower[i],upper[i]):assert a[i]*v+c[i]==abs(v)
    # The masks give a partition of the 16-dimensional sign cube.
    cells=[]
    for z in H:
        if z['kind']!='bound':continue
        P=[int(x)-1 for x in z['mask']]
        assert len(P)==16 and set(P)<={-1,0,1}
        w=[v if v else a[i] for i,v in enumerate(P)]
        d=support(z,w)+sum(c[i] for i,v in enumerate(P) if v==0)
        assert d<=bound
        for other in cells:assert any(x*y==-1 for x,y in zip(P,other))
        cells.append(P)
    assert sum(2**p.count(0) for p in cells)==65536
    r=F(1,2*L)/bound
    R=F(1,2*L)/max(last)
    move=[sign(z)*r for z in best]
    assert max(dot(best,sub(row,[v*2*L for v in move])) for row in B)==0
    return dict(cells=len(cells),coefficient=r,absolute=R,lo=rnd(r),hi=rnd(R),
                move=' '.join(map(str,map(sign,best))),dual=' '.join(map(str,best)))
def main():
    assert solve213([[0,1],[1,1]],[F(1,3),1])==[F(2,3),F(1,3)]
    H=verify(*bank(),fetch('arbre'))
    emit('bruit',[H]);print('exact',H['cells'],H['lo'],H['hi'],flush=True)
if __name__=='__main__':main()
