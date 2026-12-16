"""C200. One common odd continuous step, calibrated only on a specified subset."""
from banques import *
from puissances import gap,outcome
from bisect import bisect_left

def choices(X,Y):
    A,d=exact(X);B=A.astype('int64')
    assert np.max(abs(A))*128 < 2**60
    L,D=directions(B,Y,1);G=cost(B,Y);i,j=np.triu_indices(len(Y),1)
    g=G[i,j]+G[j,i]
    assert min(g)>0
    b=D[:,i,j]+D[:,j,i]
    result=[]
    for row in b:
        m=np.flatnonzero(row<0)
        if not len(m):
            result.append(None);continue
        # Compare exact fractions, even for near ties.
        u=int(m[(g[m]/(-row[m])).argmin()])
        assert np.all(g[u]*(-row[m])<=g[m]*(-row[u]))
        result.append((Q(int(g[u]),-int(row[u])*d),int(i[u]),int(j[u])))
    return [Q(int(t),d) for t in L],result+[None]

def choose(group):
    knots=sorted({t for a,z in group for t in a})
    best=None;spectrum=[]
    for lo,hi in zip([Q(0)]+knots[:-1],knots):
        rivals=[z[bisect_left(a,hi)] for a,z in group]
        vulnerable=[v for v in rivals if v is not None]
        if not vulnerable:continue
        q=max(v[0] for v in vulnerable)
        mark=(-len(vulnerable),q,lo,hi)
        spectrum.append(mark)
        if best is None or mark<best:best=mark
    assert best is not None
    return best,len(knots),sum(int(k[0]==best[0]) for k in spectrum)

def apply(X,lo,hi,q):
    # g(t) = sign(t) * clipped linear ramp from zero at lo to q at hi.
    R=[]
    for x in X:
        r=[]
        for a in x:
            t=Q(float(a));weight=max(0,min(hi-lo,abs(t)-lo))/(hi-lo)
            r.append(t+int(np.sign(a))*q*weight)
        R.append(r)
    d=math.lcm(*(v.denominator for r in R for v in r))
    return np.array([[int(v*d) for v in r] for r in R],dtype=object),d

def main(out):
    Z=list(samples())
    grid=[(k,choices(X,Y)) for k,X,Y in Z if k['n']==36]
    rows=[];stats=[]
    for train in (31,83,0):
        group=[o for k,o in grid if not train or k['seed']==train]
        (n,q,a,b),m,r=choose(group)
        print('fit',train,len(group),-n,float(a),float(b),float(q),'best intervals',r,m,flush=True)
        stats.append(dict(fit=train,banks=len(group),candidates=m,best_count=-n,intervals=r,low=str(a),high=str(b),amplitude_one_side=str(2*q)))
        for key,X,Y in Z:
            A,d=apply(X,a,b,2*q)
            M=gap(A@Y.T.astype(object))
            state,cycle0=outcome(M)
            i,j=np.triu_indices(len(X),1)
            w,u,v=min((M[a0][b0]+M[b0][a0],a0,b0) for a0,b0 in zip(i,j))
            if key['n']==36:print(*key.values(),state,float(w/d),flush=True)
            rows.append(dict(fit=train,**key,held=int(train!=0 and key['seed']!=train),
                    status=state,swapped=int(w<0),low_index=u,high_index=v,minimum_gap=str(Q(int(w),d)),cycle=packed(cycle0)))
    write('palier',rows,out);write('choix',stats,out)
if __name__=='__main__':run(main,['palier','choix'])
