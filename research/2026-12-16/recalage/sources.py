"""C217. Verify all C216 rows and exact primal/dual radii against the primary archives."""
from base217 import *
from graphe import verify
import hashlib
sys.path.insert(0,str(D.parent/'transport'))
from registre import banks
sys.path.insert(0,str(D))
def main():
    H=[]
    for parent in [S,D.parent/'structure']:
        for line in (parent/'SHA256SUMS').read_text('utf8').splitlines():
            sha,f=line.split('  ',1)
            assert hashlib.sha256((parent/f).read_bytes()).hexdigest()==sha
    G=group(read('optimum',S),'model','face')
    R={(int(r['model']),int(r['face'])):F(r['radius']) for r in read('graphe',S)}
    B=banks()
    assert [b['name'] for b in B]==['smol_strong','smol_adam','pythia_strong']
    N=Counter()
    for (t,k),X,Z,Y in tables():
        assert sorted(Y)==[i for i in range(128) if (i>>(k//2))&1==k%2]
        for x,i in zip(X,Y):
            N[t,i]+=1
            assert list(x)==[v*scale for v in B[t]['A'][i]]
        q,_=verify(X,Z,G[str(t),str(k)])
        assert q/scale==R[t,k]
        wrong=sum((Y[i]^Y[j]).bit_count()!=sum(a!=b for a,b in zip(Z[i],Z[j])) for i,j in pairs(64))
        assert (wrong==0)==(t<2)
        H.append(dict(model=t,face=k,rows=len(Y),columns=len(X[0]),verified=len(G[str(t),str(k)]),radius=q/scale,bad=wrong))
    assert len(N)==384 and set(N.values())=={7}
    emit('sources',H)
if __name__=='__main__':main()
