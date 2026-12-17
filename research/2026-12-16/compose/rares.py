"""C213. Heuristic search for sparse, realizable positive circuits. Verify before use."""
from inverse213 import *
def search(b,n):
    H=directions()
    A=whiten(H).reshape(-1,16);T=np.ones(len(A))
    D=np.vstack([A.T,T]);y=np.r_[np.zeros(16),1.]
    c=costs(b);z=np.tile(c,32)
    g=np.random.default_rng(744+b)
    best=np.array(list(map(int,['00022002101011200201020100020012','32332332331311233231323333323313'][int(b==3)])))
    def score(p):return sum(c[p])
    assert solve(H[np.arange(32),best].tolist())[0]=='collision'
    print('start',b,score(best),flush=True)
    for it in range(n):
        select=np.zeros((32,4),int)
        order=g.random((32,4))
        order[:,b]*=0.25
        if it%3:
            j=order.argmin(1)
            use=g.random(32)<g.uniform(.2,.8)
            j[use]=best[use]
            select[np.arange(32),j]=1
            if it%3==2:
                select[:,b]=1
                select[g.random((32,4))<.2]=1
        else:select[:]=1
        cost=(.03+z)*np.exp(g.normal(0,g.uniform(.4,2.),128))
        for t in range(5):
            ix=np.flatnonzero(select.ravel())
            r=linprog(cost[ix],A_eq=D[:,ix],b_eq=y,bounds=(0,None),method='highs-ds')
            if not r.success:break
            h=ix[r.x>1e-8];q,j=h//4,h%4
            if len(set(q))==len(q):
                w=np.full(32,b);w[q]=j
                if score(w)<score(best):
                    tag,z1,z2=solve(H[np.arange(32),w].tolist())
                    if tag=='collision':
                        best=w.copy();print(b,it,score(w),''.join(map(str,w)),flush=True)
                if t>=2:break
                cost[h]*=.33
                select[:,b]=1
                continue
            for i in set(q):
                y1=j[q==i]
                if len(y1)>1:
                    k=g.choice(y1)
                    select[i,y1[y1!=k]]=0
    return best
if __name__=='__main__':
    for b in (0,3):print('final',b,''.join(map(str,search(b,420))),flush=True)
