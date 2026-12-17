"""C215. Exhaustive block rotations, preserving network and object alignment. Descriptive finite references."""
from base215 import *
import numpy as np
axes=['evidence','letter','position']
def dist(t):
    # t has shape blocks, three orientations, metric. Cyclic rotations inside each block.
    V=np.zeros((1,t.shape[2]),dtype=np.int16)
    for S in t:V=(V[:,None,:]+S[None,:,:]).reshape(-1,t.shape[2])
    assert len(V)==3**len(t)
    return V
def run():
    T=fetch('aretes');E=fetch('effets')
    keys=['m','l','i','e','j','h','axis','recall']
    assert len(T)==len(E)==864
    for v,z in zip(T,E):
        assert all(v[k]==z[k] for k in keys)
        v['one']=1-int(z['either']);v['same']=z['one_scale']
    H=[];W=[]
    metrics=['ranks','pairs','one','same','format','vote','diagonal']
    for (m,l),Q0 in list(group(T,'m','l').items())+[(('all','all'),T)]:
        for scope in ['all','complete']:
            Q=Q0
            if scope=='complete':
                keep={(k,i) for (k,i),G in group(Q,'m','i').items() if all(int(z['recall']) for z in G)}
                Q=[r for r in Q if (r['m'],r['i']) in keep]
                if not Q:continue
            chunk=[G for k,G in group(Q,'i').items()]
            # Aggregate the two objects using the same name pair, never separate the networks.
            P=defaultdict(list)
            for G in chunk:P[int(G[0]['i'])//2].extend(G)
            A=np.array([[[sum(int(v[c]) for v in G if v['axis']==a) for c in metrics] for a in axes] for G in P.values()],dtype=np.int16)
            B=3*A-A.sum(1,keepdims=True)
            assert np.max(abs(B))<400
            Y=dist(B);z=B[:,0].sum(0)
            assert np.array_equal(Y[0],z)
            D=np.stack([np.roll(B[:,0,-3:],-j,axis=1) for j in range(3)],axis=1)
            X=dist(D)
            n=len(Y);base=dict(m=m,l=l,scope=scope,blocks=len(P),rows=len(Q)//3,trials=n)
            for j,c in enumerate(metrics):
                v=int(z[j])
                cmp=(Y[:,j]>=v).sum()
                W.append(dict(**base,metric=c,first=int(A[:,0,j].sum()),letter=int(A[:,1,j].sum()),position=int(A[:,2,j].sum()),
                    contrast=v,upper=int(cmp),lower=int((Y[:,j]<=v).sum()),two=int((abs(Y[:,j])>=abs(v)).sum())))
            for ref,Z in [('axis',Y[:,-3:]),('arm',X)]:
                d=z[-3:];a=abs(d)
                H.append(dict(**base,ref=ref,first=int(d[0]),second=int(d[1]),diagonal=int(d[2]),
                   fixed=int((abs(Z[:,2])>=a[2]).sum()),search_fixed=int((abs(Z).max(1)>=a[2]).sum()),
                   search=int((abs(Z).max(1)>=a.max()).sum()),best=int(a.max())))
    emit('rotations',W);emit('selection',H)
    for r in W:
        if r['m']=='all' and r['scope']=='all':print(*r.values())
    for r in H:
        if r['m']=='all' and r['scope']=='all':print(*r.values())
if __name__=='__main__':run()
