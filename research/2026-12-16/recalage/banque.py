"""C217. A single physical pair, two faces, their intersection and the entire bank."""
from sources import banks
from base217 import *
def nested(x,n):
    v=list(x);assert len(v)==2**n
    for a in range(n):
        w=1<<a
        for i in range(len(x)):
            if not (i&w):v[i],v[i+w]=v[i]+v[i+w],v[i]-v[i+w]
    E=[sum(z*z for i,z in enumerate(v) if i.bit_count()==k) for k in range(n+1)]
    assert sum(E)==len(x)*dot(x,x)
    return [sum(E[i+1:]) for i in range(n)]
def one(G,U,j):
    n=len(U).bit_length()-1
    assert len(U)==1<<n
    x=[int(G[i][j]*scale) for i in U]
    assert all(v/scale==G[i][j] for i,v in zip(U,x))
    a,b=U.index(109),U.index(54)
    y=x.copy();y[a],y[b]=y[b],y[a]
    E=nested(x,n);F1=nested(y,n)
    assert E[0]==F1[0]
    return E,[b-a for a,b in zip(E,F1)]
def main():
    H=[];W=[];L=[];P=[]
    f=109^54
    assert [i for i in range(7) if not ((f>>i)&1)]==[2,5]
    faces={'all':[], 'face5':[2], 'face11':[5], 'intersection':[2,5]}
    for t,b in enumerate(banks()):
        mem={}
        for tag,J in faces.items():
            U=[i for i in range(128) if all(not (((i^109)>>j)&1) for j in J)]
            n=7-len(J)
            for title,bank,c in [('external','A',16),('training','B',7)]:
                Q=[one(b[bank],U,j) for j in range(c)]
                D=[s for a,s in Q]
                mem[tag,title]=D
                for d in range(1,n):
                    z=sum(v[d] for v in D);e=sum(a[d] for a,s in Q)
                    assert e>0
                    H.append(dict(model=t,support=tag,reader=title,order=d,n=len(U),factor=rnd((e+z)/e),
                             prefer_false=int(z<0),lower=sum(v[d]<0 for v in D),delta=z))
        for title in ['external','training']:
            for u,v,w in zip(mem['face5',title],mem['face11',title],mem['intersection',title]):
                for d in [2,4]:assert u[d]==v[d]==2*w[d]
        for tag in ['face5','face11']:
            A=mem[tag,'external'];B=mem[tag,'training']
            z=[sum(v[d] for v in A) for d in range(1,6)]
            for j in range(7):
                for i in range(16):
                    diff=[z[d-1]-A[i][d]+B[j][d] for d in range(1,6)]
                    L.append(dict(model=t,support=tag,incoming=j,removed=i,changed=(f>>j)&1,
                            affine=int(diff[0]>0),all_true=int(min(diff)>0),all_false=int(max(diff)<0)))
    for (m,j),G in group(L,'model','incoming').items():
        A,B=group(G,'support').values()
        assert [x['removed'] for x in A]==[x['removed'] for x in B]
        W.append(dict(model=m,incoming=j,changed=G[0]['changed'],n=16,
             **{u:sum(a[u]*b[u] for a,b in zip(A,B)) for u in ['affine','all_true','all_false']}))
    emit('banque',H);emit('substitutions',L);emit('remplacement',W)
    for r in W:
        if r['model']==1:print(*r.values())
if __name__=='__main__':main()
