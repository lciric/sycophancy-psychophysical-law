"""Extend a common perturbation from six difficult banks to all twelve without relaxing its price."""
from douze import *
def extension(X,mode,C,k):
    targets={name:[] for name in X if name not in C}
    for r in read('cibles'):
        if r['mode']==mode and r['bank'] in targets and Q(r['k'])<=k:
            targets[r['bank']].append(parse(r['pair']))
    trials=[0]
    def visit(C):
        trials[0]+=1
        if trials[0]>50:return None
        L,V=table(X,C,mode)
        q,z,lb,ub,w=solve(V)
        if ub>k:return None
        a=C,L,z,q
        if len(C)==len(X):return a
        Z=test(X,a,k,mode)
        r=max((n for n in targets if n not in C),key=lambda j:(Z[j][0]>=0,-len(targets[j])))
        B=[list(Z[r][1:])]+targets[r][:10]
        for c in B:
            b=visit({**C,r:c})
            if b is not None:return b
        return None
    r=visit(C)
    return r,trials[0]
def main():
    dataset={k:(*dyadic(X),Y) for k,X,Y in samples()}
    G=[];H=[];J=[]
    for mode in ('common','odd'):
        d,X,_=grid(dataset,mode)
        B={k:t for k,t in X.items() if 'adam' in k}
        if mode=='common':
            Z=read('candidats');k=Q(Z[0]['threshold'])
            C={r['bank']:parse(r['selected']) for r in Z if r['selected']}
            H+=[r for r in read('coupures_duales') if r['mode']==mode]
        else:
            k,a,P,n=search(B,mode,5000)
            print('odd',fmt(k),n,len(P));H+=P
            if a is None:continue
            C=a[0]
        r=Q(math.floor(k*10**5)+1,10**5)
        for increment in [0,.001,.1,1,5,50,500,5000]:
            cap=r+Q(str(increment));ans,tries=extension(X,mode,C,cap)
            print(mode,fmt(cap),tries,'complete',ans is not None)
            if ans is not None:
                r=cap
                break
        if ans is None:continue
        C,L,z,q=ans;Z=test(X,ans,r,mode)
        assert all(g<0 for g,i,j in Z.values())
        for key,(v,i,j) in Z.items():
            J.append(dict(mode=mode,bank=key,unit=d,selected=pack(C[key]),best=pack([i,j]),gap=v,threshold=str(k),
                     ratio=str(r),den=q))
        for i,v in enumerate(z):G.append(dict(mode=mode,lo=L[i],hi=L[i+1],step=v))
        write('uniques',J);write('fins',G)
    write('obstacles',H)
if __name__=='__main__':main()
