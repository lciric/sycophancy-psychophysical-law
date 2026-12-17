"""C206. Seven binary signs. What can five signed counts express, with or without a quadratic?"""
from comptes import *
def normalized_axes(cols):
    return [0]+[sum(((u>>j)&1)<<i for i,u in enumerate(cols[1:])) for j in range(4)]
def main():
    c=cubes()[0];Z=axes(c)
    H=[];W=[];L=[];P=[]
    # Complement input coordinates to make first axis positive, reverse each other axis
    # to make first column positive, permute the six other coordinates.
    cols=np.array([(0,)+s for s in choose(range(1,16),6)])
    powers=10**np.arange(4)
    words=((np.arange(16)[:,None]>>np.arange(4))&1)@powers
    T=words[cols]
    scores=T@c.X.T+10000*c.X.sum(1)
    assert scores.max()<10**5
    def distinct(v):return 1+np.count_nonzero(np.diff(np.sort(v,axis=1),axis=1),axis=1)
    n=distinct(scores);pairs0=distinct(scores[:,c.X.sum(1)==2])
    for key,count in sorted(Counter(zip(n.tolist(),pairs0.tolist())).items()):
        H.append(dict(profiles=key[0],pair_sums=key[1],sets=count))
    assert len(cols)==5005 and n.max()==126 and sum(pairs0==21)==105
    A=[0,15,22,36,56]
    S=Z[:,A]
    groups=defaultdict(list)
    for i,t in enumerate(S):groups[tuple(t)].append(i)
    collisions=sorted(ids for ids in groups.values() if len(ids)>1)
    assert collisions==[[25,70],[57,102]]
    assert len(np.unique(Z[:,A+[1]],axis=0))==128
    for i,z in enumerate(S):
        W.append(dict(i=i,counts=enc(z),x0=c.X[i,0],x0x5=c.X[i,0]*c.X[i,5],extra=Z[i,1]))
    for bank in cubes():
        Y=bank.M
        a=Y[25]-Y[70]
        b=Y[57]-Y[102]-a
        e=Y-c.X[:,0,None]*(a+c.X[:,5,None]*b)
        assert all(np.all(e[g]==e[g[0]]) for g in groups.values())
        for q in range(16):
            L.append(dict(model=bank.key,q=q,scale=bank.scale,a=a[q],b=b[q],levels=len(groups)))
    # Four axes have at most 94 count cells if all projective columns are distinct.
    # This is not a classification of orders. Count dimensions of the real vector spaces.
    for k in range(1,5):
        d=1<<(k-1)
        sets=list(itertools.combinations_with_replacement(range(d),7))
        cols=np.array(sets)
        T=words[cols]
        y=distinct(T@c.X.T+10000*c.X.sum(1))
        P.append(dict(axes=k,types=len(sets),max_cells=int(y.max()),example=enc(cols[y.argmax()]),upper_plus_29=int(y.max()+29)))
    write('signatures',H);write('code',W);write('quadratiques',L);write('plafond',P)
    print(P,flush=True)
if __name__=='__main__':main()
