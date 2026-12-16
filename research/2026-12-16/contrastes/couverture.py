"""C200. Necessary number of positive ramps confined to gaps in the observed absolute values."""
from palier import *

def masks(X,Y):
    U,d=exact(X);K,B=directions(U.astype('int64'),Y,1)
    n=len(X)
    # A negative directed cycle defeats identity, even when no transposition does.
    C=B.copy();negative=np.zeros(len(K),bool)
    for k in range(n):
        C=np.minimum(C,C[:,:,k,None]+C[:,None,k,:])
        ix=np.diagonal(C,axis1=-2,axis2=-1).min(axis=1)<0
        negative|=ix
        C[ix]=0
    pair=(B+B.transpose(0,2,1)).min(axis=(1,2))<0
    assert np.all(~pair|negative)
    return [Q(int(t),d) for t in K],list(map(int,pair))+[0],list(map(int,negative))+[0]
def minimum(sets,n):
    L={0:[]};all0=(1<<n)-1
    for _ in range(n):
        for u,w in list(L.items()):
            for v in sets:
                if u|v not in L:L[u|v]=w+[v]
        if all0 in L:return L[all0]
    return None
def scan(B):
    K=[masks(X,Y) for k,X,Y in B]
    points=sorted(set(t for u,_,_ in K for t in u))
    rows=[]
    for lo,hi in zip([Q(0)]+points[:-1],points):
        tag=[]
        for i in [1,2]:
            tag.append(sum(g[i][bisect_left(g[0],hi)]<<j for j,g in enumerate(K)))
        rows.append(dict(lo=str(lo),hi=str(hi),pair=tag[0],anycycle=tag[1]))
    for name in ['pair','anycycle']:
        s={z[name] for z in rows}
        print(name,len(s),max(k.bit_count() for k in s),minimum(s,len(B)),flush=True)
    return rows
def main(out):
    Z=[(k,X,Y) for k,X,Y in samples() if k['n']==36]
    write('couverture',scan(Z),out)
if __name__=='__main__':run(main,['couverture'])
