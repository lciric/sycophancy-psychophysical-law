"""C199. Pairwise optimality of the true assignment, for a whole family of spectral weights."""
from moteur import *
from fractions import Fraction as F

def bounds(x,y):
    # Gains interpolate as (1-a)x + a y. Nonpositive is necessary at truth.
    lo,hi=F(0),F(1);left=right=-1;impossible=-1
    for j,(s,t) in enumerate(zip(x,y)):
        s=int(s);t=int(t)
        if s>0 and t>0:impossible=j;break
        if s>0 and F(s,s-t)>lo:lo=F(s,s-t);left=j
        if t>0 and F(-s,t-s)<hi:hi=F(-s,t-s);right=j
    return lo,hi,left,right,impossible
def fraction(z):return str(z)
def score(X,target):
    n=len(X)
    Q=fixed(project(target,7)[0]).astype('int64')
    M,r=projections(X)
    assert r==16
    i,j=np.triu_indices(n,1)
    G={}
    for tag in ARMS:
        A=fixed(M[tag]).astype('int64')
        z=gains(A,Q)
        assert np.array_equal(z,z.T)
        u,v=np.unravel_index(z.argmax(),z.shape)
        change=np.arange(n);change[u],change[v]=change[v],change[u]
        assert val(A,Q,np.arange(n))-val(A,Q,change)==2*z[u,v]
        G[tag]=z[i,j]
    x,y=G['six'],G['full']
    L,H,l,h,fail=bounds(x,y)
    valid=int(fail<0 and L<=H)
    if valid:
        for a in (L,H):
            assert all(int(s)*(a.denominator-a.numerator)+int(t)*a.numerator<=0 for s,t in zip(x,y))
    def code(k):return '' if k<0 else str(i[k])+'-'+str(j[k])
    row=dict(feasible=valid,lower=fraction(L) if fail<0 else '',upper=fraction(H) if fail<0 else '',
             one_swap_blocks=code(fail),lower_from=code(l),upper_from=code(h),unrounded_weight_tenth=int(max(9*x+y)<=0))
    detail=[]
    for tag in ARMS:
        a=G[tag];k=int(np.argmax(a));diff=np.flatnonzero(target[i[k]]!=target[j[k]])
        row[tag]=int(sum(a>0))
        detail.append(dict(arm=tag,positive=int(sum(a>0)),tie=int(sum(a==0)),max_gain=int(2*a[k]),
                  row1=i[k],row2=j[k],depth=len(diff),bits='-'.join(map(str,diff)),
                  axes03=int(tuple(diff)==(0,3)),opposed03=int(tuple(diff)==(0,3) and target[i[k],0]!=target[i[k],3])))
    return row,detail
def main(out):
    assert bounds([1,-3],[-1,1])[:2]==(F(1,2),F(3,4))
    a,b,_,_,f=bounds([2,-1],[-1,2]);assert a>b and f<0
    assert bounds([1],[2])[-1]==0
    R=[];W=[]
    for key,X,Y,t,target,old in data199():
        if key['kind']!='intact':continue
        row,z=score(X,target)
        R.append(dict(**key,**row))
        W.extend([dict(**key,**a) for a in z])
    write('frontiere',R,out);write('echanges',W,out)
    for m,c in [('smol','strong'),('smol','adam'),('pythia','strong')]:
        for n in (24,36):
            B=[z for z in R if z['model']==m and z['mode']==c and not z['selected'] and z['n']==n]
            assert len(B)==31
            print(m,c,n,*[sum(z[arm]>0 for z in B) for arm in ARMS],sum(z['feasible']==0 for z in B))
if __name__=='__main__':replay199(main,['frontiere','echanges'])
