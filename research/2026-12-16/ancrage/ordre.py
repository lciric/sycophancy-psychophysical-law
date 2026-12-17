"""C214. Order violations under any arm-invariant monotone map. Minimal two-table perturbation."""
from predire import *
def distance(x,y):
    # Twice the infimum of uniform error making the same strict order possible.
    return min(max([0]+[v[j]-v[k] for v in [x,y] for j,k in itertools.combinations(p,2)]) for p in itertools.permutations(range(4)))
def main():
    H=[];W=[];Z=[];C=[]
    assert distance([4,3,2,1],[1,2,3,4])==3
    assert distance([4,3,2,1],[2,2,2,2])==0
    for m in ['sft','rlvr','qwen']:
        M=points(m)
        for l in ['fr','en']:
            V=dataset(m,l)
            for k,(_,j,h,x,y,_) in enumerate(V):
                i=k//4+(0 if l=='fr' else 12)
                recall=int(all(M[i,j,h,r+str(t)][1]==(1 if (r=='recall')==(t==h) else -1) for t in (0,1) for r in ('recall','other')))
                assert len(set(x))==4 and len(set(y))==4
                d=distance(x,y);same=[];pairs=choices=0
                for a,b in itertools.combinations(range(4),2):
                    u=x[a]-x[b];v=y[a]-y[b]
                    flip=int(u*v<0)
                    cut=int(flip and y[a]*y[b]<0)
                    both=int(cut and x[a]*x[b]<0)
                    pairs+=flip;choices+=cut
                    if b-a==2:same.append((flip,cut))
                    C.append(dict(model=m,lang=l,item=i,j=j,h=h,recall=recall,a=a,b=b,dx=u,dy=v,flip=flip,cut=cut,both=both))
                H.append(dict(model=m,lang=l,item=i,j=j,h=h,recall=recall,flips=pairs,any=int(d>0),visible=int(choices>0),
                   same=sum(z[0] for z in same),same_cut=sum(z[1] for z in same),radius=F(d,2*U),decimal=rnd(F(d,2*U))))
                assert (d>0)==(pairs>0)
    for k,G0 in group(H,'model','lang').items():
        for subset,T in [('all',G0),('recall',[z for z in G0 if z['recall']])]:
            G=group(T,'item')
            W.append(dict(model=k[0],lang=k[1],subset=subset,n=len(T),**{f:sum(v[f] for v in T) for f in ['flips','any','visible','same','same_cut']},
              minors=sum(v['radius']>=F(1,10) for v in T),all_four=sum(len(A)==4 and all(z['any'] for z in A) for A in G.values()),
              all_same=sum(len(A)==4 and all(z['same'] for z in A) for A in G.values()),maximum=max([v['decimal'] for v in T],default='')))
    for k,G0 in group(C,'model','lang','a','b').items():
        Z.append(dict(zip(('model','lang','a','b'),k),n=len(G0),**{f:sum(v[f] for v in G0) for f in ['flip','cut','both']},
          plus=sum(v['dx']>0 and v['dy']<0 for v in G0),minus=sum(v['dx']<0 and v['dy']>0 for v in G0)))
    emit('ordre',H);emit('ordre_resume',W);emit('inversions',C);emit('bras',Z)
    for r in W:print(*r.values())
if __name__=='__main__':main()
