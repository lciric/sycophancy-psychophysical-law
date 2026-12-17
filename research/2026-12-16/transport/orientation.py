"""C211. Exact conditional null over all 2**32 context-dependent bit swaps."""
from polar import *
from panneaux import factors
def relabel(p):
    # Return the single admissible assignment of orientations for perfect matching, if any.
    if not np.all((p==I)|((p==(I^9))&(Q[:,0]!=Q[:,3]))):return None
    assert len(set(p.tolist()))==128
    return sum(int(p[i]!=i)<<j for j,i in enumerate(weak))
def main():
    fake=I.copy();fake[[1,8]]=fake[[8,1]]
    assert relabel(fake)==1
    fake[[0,9]]=fake[[9,0]];assert relabel(fake) is None
    H=[];W=[];Z=[]
    for s,t in [(0,1),(1,0)]:
        X,x,Y,y=load_pair(s,t,823)
        assert not np.array_equal(x,y)
        groups=[('all',[(tuple(range(16)),16)]),('ranks',[(tuple(range(16)),j) for j in range(1,17)])]
        groups+=[('m'+str(k),[(p,k) for p in itertools.combinations(range(16),k)]) for k in range(1,4)]
        for label,panels in groups:
            possible=set();compatible=hit=0;direct=0
            for P,k in panels:
                a=polar(X[:,P],k);b=cp(Y[:,P])
                C=b@a.T
                p=x[match(-C)][np.argsort(y)]
                v=relabel(p)
                if v is not None:
                    # Exclude an arbitrary resolution of exact score ties.
                    J=np.argsort(x)[p[y]]
                    order=match(-C+(J[:,None]==I[None,:])*1e-12)
                    if not np.array_equal(order,J):
                        direct+=1;continue
                    possible.add(v);compatible+=1;hit+=int(v==0)
                    W.append(dict(s=s,t=t,trial=label,k=k,panel=' '.join(map(str,P)),mask=hex(v)))
            H.append(dict(s=s,t=t,trial=label,candidates=len(panels),consistent=compatible,excluded=direct,
                      distinct=len(possible),actual=hit,denominator=2**32))
            print(H[-1],flush=True)
        for k in [3,4,5,6,7,8,9,10,12,16]:
            R=polar(X,k)
            for name,A in [('raw',Y),('center',cp(Y))]:
                p=x[match(-A@R.T)][np.argsort(y)]
                z=score(I,p)
                # Independent row matching with the same score matrix.
                scores=A@R.T
                independent=x[scores.argmax(1)][np.argsort(y)]
                gaps=scores[np.arange(128),np.argsort(x)[y]]-np.max(np.where(x[None,:]==y[:,None],-np.inf,scores),axis=1)
                Z.append(dict(s=s,t=t,k=k,target=name,collective=z['correct'],alone=int((independent==I).sum()),
                    advantage=int(z['correct']-(independent==I).sum()),local_worst=rnd(gaps.min()),
                    local_exact=int((gaps>0).sum())))
    write('orientations',H);write('codes',W);write('comparatif',Z)
if __name__=='__main__':main()
