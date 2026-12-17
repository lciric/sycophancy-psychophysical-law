"""C206. Sufficient margins, leave-one-object objections, and complete-block randomization."""
from classement import survivors
from comptes import *
def bits(p):return sum(1<<int(j) for j in p)
def survivors4(masks,two,candidates):
    assert set(two)<=set(masks)
    U=candidates
    for m in set(masks)-set(two):
        U=U[(U&np.uint64(m))!=U]
        if not len(U):break
    return U
def threshold(ms,k):
    # For each possible subset form the strongest available lower bound on
    # separation. Return the smallest bound across all candidate subsets.
    axes0=np.fromiter((bits(p) for p in choose(range(64),k)),dtype=np.uint64)
    for m,v in sorted(ms.items(),key=lambda z:-z[1]):
        prev=axes0
        axes0=axes0[(axes0&np.uint64(m))!=axes0]
        if not len(axes0):return v,int(prev[0])
    return 0,int(axes0[0])
def main():
    H=[];W=[];L=[]
    banks=cubes()
    F=faces(banks[0]);M=cover(axes(banks[0]),F)
    universe=sorted(set(map(int,M.ravel()))-{0})
    two=tuple(m for m in universe if m.bit_count()==32);assert len(two)==42
    cand=np.array([bits(p) for p in survivors(two,4)],dtype=np.uint64)
    assert len(cand)==13440
    ref={int(v['mask'],16) for v in read('collectifs') if v['model']=='pythia_strong'}
    assert len(survivors4(ref,two,cand))==0
    for c in banks:
        scores=signed_levels(c.M,F)
        tab={m:np.maximum(0,scores[(M==m).any(1)].max(0)) for m in universe}
        if c.key!='smol_strong':
            for j in range(9):
                keep=np.arange(16)//2!=j
                masks=[m for m,v in tab.items() if v[keep].max()>0]
                left=len(survivors4(masks,two,cand))
                W.append(dict(model=c.key,omitted=c.objects[2*j] if j<8 else 'none',masks=len(masks),remain4=left))
        peak={m:int(t.max()) for m,t in tab.items() if t.max()>0}
        for k in range(1,5):
            n,x=threshold(peak,k)
            H.append(dict(model=c.key,k=k,gap=n,scale=c.scale,lower_radius=fmt(n/(2*c.scale)),
                 most_difficult=enc(i for i in range(64) if x>>i&1)))
        print(c.key,[x['lower_radius'] for x in H if x['model']==c.key],flush=True)
        rng=np.random.default_rng(206443)
        for rep in range(31):
            Y=c.M[rng.permutation(128)]
            # Subset of columns first. Stop as soon as every quadruple fails.
            have=set()
            for a in range(0,16,4):
                z=signed_levels(Y[:,a:a+4],F).max(1)>0
                have.update(set(map(int,M[z].ravel()))-{0})
                if set(two)<=have and not len(survivors4(have,two,cand)):break
            n=len(survivors4(have,two,cand)) if set(two)<=have else len(survivors(have,4))
            L.append(dict(model=c.key,rep=rep,columns=a+4,covered=len(have),remain=n))
        print('null at five',sum(x['model']==c.key and x['remain']==0 for x in L),flush=True)
    write('rayons',H);write('retraits',W);write('hasard',L)
if __name__=='__main__':main()
