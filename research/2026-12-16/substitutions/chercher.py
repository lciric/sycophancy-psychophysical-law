"""Reselect the triple after permuting the interpretation of entire cards."""
from triades import *
import numpy as np
perm=np.array(list(itertools.permutations(range(3))),dtype=int)
def pattern(D,q):
    # For covering + pairwise compatibility the outer intervals must each extend on one side only.
    a,b,c=[D[q[:,i],:] for i in range(3)]
    def test(a,b):
        l,h=a[:,:,0],a[:,:,1];x,y=b[:,:,0],b[:,:,1];u,v=c[:,:,0],c[:,:,1]
        return (l<u)&(u<x)&(x<h)&(h<v)&(v<y), (u<l)&(h<x)&(y<v)
    a0,b0=test(a,b);a1,b1=test(b,a)
    return (a0|a1).astype(int)-(b0|b1).astype(int)
def scan(t,model,U):
    for j,h in sorted(set((j,h) for i,j,h,r in U)):
        table={i:np.array([[v[s][1],v[s][0]] for s in R]) for i,p,q,v in U if p==j and q==h}
        ids=[i for i in table if np.all(table[i][:,0]<table[i][:,1])]
        q=np.array([(a,b,c) for c in ids for a,b in itertools.combinations([x for x in ids if x!=c],2)])
        if len(q)==0:continue
        D=np.zeros((max(table)+1,3,2))
        for i,v in table.items():D[i]=v
        u=pattern(D,q)
        # Permuting the voice of every object separately needs all 3 x 3 x 3 interval tests.
        bank=[]
        for a,b,c in itertools.product(range(3),repeat=3):
            Z=np.stack([D[q[:,i],v] for i,v in enumerate([a,b,c])],axis=1)
            bank.append(pattern(Z.reshape(-1,1,2),np.arange(Z.shape[0]*3).reshape(-1,3))[:,0])
        bank=np.array(bank)
        assert np.array_equal(bank[[0,13,26]].T,u)
        for ia,ib,ic in itertools.product(range(6),repeat=3):
            p=bank[9*perm[ia]+3*perm[ib]+perm[ic]].T
            select=(np.abs(p).sum(1)==3)&(abs(p.sum(1))==1)
            for k in np.flatnonzero(select):
                x,y,z=map(int,q[k]);s=int(np.flatnonzero(p[k]!=p[k].sum())[0])
                yield dict(sample=t,model=model,code=j,false_position=h,x=x,y=y,z=z,voice=R[s],sign=int(p[k,s]),
                           px=ia,py=ib,pz=ic)
def main():
    H=[]
    for t,X,_ in batches():
        if t=='path':continue
        for model,U in X.items():H.extend(scan(t,model,U))
    def key(r):return tuple(str(r[k]) for k in ['sample','model','code','false_position','x','y','z','voice','sign'])
    actual={key(r) for r in H if max(r['px'],r['py'],r['pz'])==0}
    assert actual=={key(r) for r in read('triples') if r['strict']=='1'}
    print('events',len(H),'observed',len(actual))
    write('permutations',H)
    # Whole objects share permutations across all their versions, including their two codings.
    n=20000;rng=np.random.default_rng(202)
    P={k:rng.integers(6,size=(16,n),dtype=np.int8) for k in ('fr','en','cards')}
    A={};expected=Counter()
    for r in H:
        g=r['sample'] if r['sample'] in ('fr','en') else 'cards'
        p=P[g];flag=(p[r['x']]==r['px'])&(p[r['y']]==r['py'])&(p[r['z']]==r['pz'])
        for group in ('all',g):
            for v in ('any',r['voice']):
                for mode in ['search']+(['fixed'] if key(r) in actual else []):
                    i=(mode,group,v)
                    expected[i]+=1
                    if i not in A:A[i]=np.zeros(n,dtype=int)
                    A[i]+=flag
    J=[]
    for k,Y in sorted(A.items()):
        mode,g,s=k
        observed=sum((s=='any' or r[-2]==s) and (g=='all' or r[0]==g) for r in actual)
        J.append(dict(rule=mode,lot=g,voice=s,observed=observed,numerator=expected[k],den=216,mean=fmt(expected[k]/216),
                      draws=n,sample_mean=fmt(Y.mean()),ge2=sum(Y>=2),ge1=sum(Y>=1),max=Y.max()))
    write('prix',J)
    for r in J:
        if r['lot']=='all':print(*r.values())
if __name__=='__main__':main()
