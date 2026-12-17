"""C216. Integer check of the decoder and raw rival. No optimisation, no truth key at selection."""
from base216 import *
def correlations(X,Z,A,B):
    # A maps original margins into predicted signs. B maps predicted signs back into observed margins.
    assert len(A)==6 and len(B)==16
    den=scale*unit
    err=[max(abs(dot(row[:-1],x)+row[-1]*scale-z[j]*den) for x,z in zip(X,Z)) for j,row in enumerate(A)]
    norm=[sum(map(abs,row[:-1])) for row in A]
    pred=[[scale*(dot(b[:-1],z)+b[-1]) for b in B] for z in Z]
    actual=[[v*unit for v in x] for x in X]
    def distance(i,j):return max(abs(a-b) for a,b in zip(actual[i],pred[j]))
    cost=[distance(i,i) for i in range(64)]
    D=max(cost)
    c=[max(abs(pred[i][j]-actual[i][j]) for i in range(64)) for j in range(16)]
    # For each possible alternative cube, bound the maximal error on a sign by the triangle inequality.
    axes=sum(2*(e*unit+n*D)<den*unit for e,n in zip(err,norm))
    axes1=sum(e*unit+n*D<den*unit for e,n in zip(err,norm))
    # With four common axes, each two-bit slice is balanced. A uniform error below one excludes XOR and varying orientations.
    raw=int(axes==6 or (axes>=4 and axes1==6))
    # Also test using a separate absolute tolerance for each of the 16 raw outputs.
    ell=[sum(abs(v)*t for v,t in zip(a[:-1],c)) for a in A]
    ae=sum(2*(e*unit+n)<den*unit for e,n in zip(err,ell))
    ae1=sum(e*unit+n<den*unit for e,n in zip(err,ell))
    per=int(ae==6 or (ae>=4 and ae1==6))
    alt=sorted((max(distance(i,j),distance(j,i)),i,j) for i,j in pairs(64))
    good=[(i,j) for v,i,j in alt if v<=D]
    matched=[];seen=set()
    for i,j in good:
        if i not in seen and j not in seen and len(matched)<15:
            seen.update([i,j]);matched.append((i,j))
    # Any product of <=15 disjoint swaps fixes >=34 vertices. Only identity isometry does that.
    v,i,j=alt[0]
    assert not raw or not good
    fixed=[e*4<den for e in err]
    # If exactly one coordinate remains, two opposite orientations require error >=1.
    simple=int(all(fixed))
    refined=int(simple or (sum(fixed)>=4 and max(err)*2<den))
    return dict(inverse=rnd(max(err)/den),small=sum(fixed),transformed=simple,refined=refined,
          forward=rnd(D/den),axes=axes,raw=raw,variable=per,swaps=len(good),matching=len(matched),
          alternatives=2**len(matched),first=i,second=j,swap_distance=ham(Z[i],Z[j]),ratio=rnd(max(D,v)/D),
          **{'w'+str(i):rnd(e/den) for i,e in enumerate(err)}),matched
def proposed():
    P=group(read('proposition'),'model','face','kind')
    for (t,k),X,Z,y in tables():
        a,b=[[parse(r['coef']) for r in P[str(t),str(k),kind]] for kind in ('inverse','forward')]
        yield t,k,X,Z,y,a,b
def main():
    H=[];W=[];L=[]
    for t,k,X,Z,y,A,B in proposed():
        r,M=correlations(X,Z,A,B)
        d=sum(ham(Z[i],Z[j])!=(y[i]^y[j]).bit_count() for i,j in pairs(64))
        H.append(dict(model=t,face=k,exact=int(d==0),errors=d,**r))
        for i,j in M:L.append(dict(model=t,face=k,i=i,j=j,h=ham(Z[i],Z[j])))
    for (m,),G in group(H,'model').items():
        z=dict(model=m,n=len(G))
        for a in ('exact','transformed','refined','raw','variable'):
            z[a]=sum(v[a] for v in G)
        for a in ['inverse','forward','matching','axes','ratio']:
            z['min_'+a]=min(v[a] for v in G);z['max_'+a]=max(v[a] for v in G)
        z['ambiguous']=sum(v['swaps']>0 for v in G)
        W.append(z);print(*z.values(),flush=True)
    emit('calcul',H);emit('totaux',W)
    if L:emit('echanges',L)
if __name__=='__main__':main()
