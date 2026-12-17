"""C211. Equal capacity partitions of the eight presentations of each item."""
from cycles import *
def split(k):
    return sum((1<<v) for v in range(8) if (k&v).bit_count()%2)
masks=[split(k) for k in range(8)]
names=['constant','accuracy','wrong_seat','designated_name','true_letter','designated_letter','first_vote','triple']
def bounds(G,dx):
    # Sharp joint lower and upper bounds at output tolerance dx/100.
    # Return scaled units of 100*U. None denotes a missing path.
    E=edges(G,dx)
    V={(i,j):100*v-2*dx*U for (i,j),(v,_) in E.items()}
    for k in range(3):
        for i,j in itertools.product(range(3),repeat=2):
            if (i,k) in V and (k,j) in V:
                t=V[i,k]+V[k,j];V[i,j]=max(t,V.get((i,j),t))
    if any(V.get((i,i),0)>0 for i in range(3)):return None
    return V
def directional(G,dx):
    W,R=[bounds([v for v in G if v['t']==k],dx) for k in [0,1]]
    if W is None or R is None:return -1,-1,0
    def forced(i):return int(all((i,j) in W and (j,i) in R and W[i,j]+R[j,i]>0 for j in [0,1,2] if j!=i))
    # Minimum and maximum of (self - control)_wrong - (self - control)_right.
    pos=forced(0)
    neg=int(all((j,0) in W and (0,j) in R and W[j,0]+R[0,j]>0 for j in (1,2)))
    specific=int(any((0,j) in W and (j,0) in R and W[0,j]+R[j,0]>0 for j in (1,2)))
    return pos,neg,specific
def costs(G,dx):
    G=sorted(G,key=lambda v:4*v['j']+2*v['h']+v['t'])
    assert len(G)==8
    for v in G:
        a=4*v['j']+2*v['h']+v['t']
        assert masks[3]>>a&1==v['h']^v['t']
        assert masks[5]>>a&1==v['j']^v['t']
    A=[edges([v],dx) for v in G];T=[{}]
    for e in A:
        T+= [{k:max(t.get(k,u),u) for k,u in list(t.items())+list(e.items())} for t in T]
    def objective(m):
        v=max(req(T[m])[0],req(T[255-m])[0])
        assert (v*12*U).denominator==1
        return int(v*12*U)
    C=[objective(i) if i%2==0 else None for i in range(256)]
    assert C[0]==12*U*req(edges(G,dx))[0]
    assert C[masks[1]]==12*U*max(req(edges(G[::2],dx))[0],req(edges(G[1::2],dx))[0])
    return C
def main():
    H=list(sample());S=[];W=[];Z=[];A=[]
    for (a,b,l),G in group(H,'source','target','lang').items():
        B=list(group(G,'i').values())
        assert len(B)==12
        for dx in (0,10,25):
            C=[costs(g,dx) for g in B]
            def fail(t):return int(100*t>12*U*dx)
            for i,g in enumerate(B):
                pos,neg,one=directional(g,dx)
                costs0=[C[i][k] for k in masks]
                assert (pos==-1)==bool(fail(costs0[1]))
                z=dict(source=a,target=b,lang=l,i=g[0]['i'],dx=dx,new=sum(v['new'] for v in g)//2,
                       forced=pos,inverse=neg,one=one,controls=sum(v['full'] for v in g)//2,
                       **{label:rnd(v/(12*U)) for label,v in zip(names,costs0)},
                       feasible=sum(not fail(C[i][k]) for k in range(2,256,2)))
                S.append(z)
            def stats(k,idx):
                q=[C[i][k] for i in idx]
                return (sum(map(fail,q)),sum(q),k)
            def evalset(name,P):
                n,c,k=min(stats(k,range(12)) for k in P)
                W.append(dict(source=a,target=b,lang=l,dx=dx,method=name,mask=k,fails=n,
                       mean=rnd(c/(12*U*12)),selected=names[masks.index(k)] if k in masks else 'other'))
                return n
            for name,k in zip(names,masks):evalset(name,[k])
            exact=evalset('linear',masks[1:]);evalset('free',range(2,256,2))
            if dx==10:
                for method,choices in [('linear',masks[1:]),('free',range(2,256,2))]:
                    for unit in (1,2):
                        for b0 in range(0,12,unit):
                            idx=[i for i in range(12) if not b0<=i<b0+unit]
                            train,_,k=min(stats(k,idx) for k in choices)
                            score,c,_=stats(k,range(b0,b0+unit))
                            Z.append(dict(source=a,target=b,lang=l,method=method,unit=unit,first=b0,
                                mask=k,selection=names[masks.index(k)] if k in masks else 'other',
                                train=train,errors=score,loss=rnd(c/(12*U))))
                # Rotate parity names by an invertible linear map of order seven.
                # This is a label challenge, not randomized experimental assignment.
                cycle=[1,2,4,3,6,7,5]
                M=[[stats(masks[k],range(2*j,2*j+2))[0] for k in cycle] for j in range(6)]
                import numpy as np
                V=np.array(M[0],dtype=int)[None,:]
                for row in M[1:]:
                    V=(V[:,None,:]+np.array([row[k:]+row[:k] for k in range(7)])[None,:,:]).reshape(-1,7)
                assert len(V)==16807 and V[0].min()==exact
                A.append(dict(source=a,target=b,lang=l,observed=exact,rotations=len(V),
                   refit_as_good=int((V.min(1)<=exact).sum()),frozen_as_good=int((V[:,0]<=V[0,0]).sum()),
                   frozen=int(V[0,0]),lowest=int(V.min())))
    write('objets',S);write('partages',W);write('hors_bloc',Z);write('permutations',A)
    for z in W:
        if z['lang']=='fr' and z['source']=='sft' and z['target']=='math' and z['dx']==10:print(z)
if __name__=='__main__':main()
