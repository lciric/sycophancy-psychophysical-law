"""Snap a candidate common deformation to an exact fractional solution."""
from douze import solve
from couverture import *
def repair(V,z,q,K):
    # Unknown increments are between zero and one. For each tie, <w,row>=-sum(row)/(K-1).
    x=[Q(v,q) for v in z]
    unk=[j for j,t in enumerate(x) if 0<t<1]
    piv={}
    for row in V:
        b=-sum(row)/(K-1)
        if abs(sum(v*t for v,t in zip(row,x))-b)>Q(sum(row),10**6):continue
        d={j:Q(row[j]) for j in unk if row[j]}
        rhs=b-sum(v for v,t in zip(row,x) if t==1)
        while d:
            k=min(d);a=d.pop(k)
            if k not in piv:
                piv[k]=({j:v/a for j,v in d.items()},rhs/a);break
            p,b=piv[k]
            for j,u in p.items():d[j]=d.get(j,0)-a*u
            rhs-=a*b;d={j:v for j,v in d.items() if v}
        else:assert rhs==0
    for k in sorted(piv,reverse=True):
        p,b=piv[k]
        x[k]=b-sum(v*x[j] for j,v in p.items())
    assert all(0<=t<=1 for t in x)
    return x
def exact(X,d,mode,C,K):
    L,V=sums(X,mode,C)
    q,z,low,hi,w=solve(V)
    print(mode,fmt(low),fmt(hi),fmt(K))
    a=repair(V,z,q,K)
    g=[sum(v*(1+t*(K-1)) for t,v in zip(a,row)) for row in V]
    assert max(g)==0
    assert max(a)==1
    H=[dict(mode=mode,unit=d,ratio=str(K),start=u,end=v,fraction=str(t))
         for (u,v),t in zip(itertools.pairwise(L),a)]
    J=[dict(mode=mode,bank=k,i=i,j=j,gap=str(b)) for (k,i,j),b in zip(C,g)]
    return H,J
def main():
    dataset={k:(*dyadic(X),Y) for k,X,Y in samples()}
    G=[];Z=[]
    for mode,K in [('common',Q(3510489,26741)),('odd',Q(6874181,13432))]:
        d,X=grid(dataset,mode)
        C=[(z['bank'],*parse(z['selected'])) for z in read('uniques') if z['mode']==mode]
        if mode=='odd':
            C=[(k,8,30) if k=='pythia_sgd_31_36' else (k,18,32) if k=='smol_sgd_83_36' else (k,i,j) for k,i,j in C]
            W=list(core(mode))+[('pythia_sgd_31_36',8,30),('pythia_sgd_83_36',18,32),('smol_sgd_83_36',18,32)]
            K=ratio(combine(sums(X,mode,W)[1],[1,1,1,4,4]))
            print('odd exact',K)
        H,J=exact(X,d,mode,C,K)
        G+=H;Z+=J
    write('exact',G);write('cycles',Z)
if __name__=='__main__':main()
