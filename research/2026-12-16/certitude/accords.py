"""C216. Same rows, two disjoint readings, including coherent vs incoherent identity faults."""
from base216 import *
def distances(z):
    assert len(set(z))==len(z)==64
    return bytes((z[i]^z[j]).bit_count() for i,j in pairs(64))
def mismatch(x,y):return sum(u!=v for u,v in zip(x,y))
def main():
    H=[];W=[]
    L=group(read('lectures'),'model','face')
    P={(int(r['model']),int(r['face']),r['panel']):int(r['bad']) for r in read('permuter',S)}
    for (t,k),X,Z,y in tables():
        a={r['panel']:list(bytes.fromhex(r['code'])) for r in L[str(t),str(k)]}
        Y=distances(y)
        D={u:distances(v) for u,v in a.items()}
        for name,tag in [('first','front'),('last','back'),('lure','lure')]:
            assert mismatch(Y,D[name])==P[t,k,tag]
        for tag,p,q in [('halves','first','last'),('alternate','even','odd'),('one','firstSwap','last'),('both','firstSwap','lastSwap'),('shuffled','lureA','lureB')]:
            e=mismatch(D[p],D[q]);u=mismatch(Y,D[p]);v=mismatch(Y,D[q])
            H.append(dict(model=t,face=k,kind=tag,discord=e,a=u,b=v,agree=int(e==0),false=int(e==0 and u>0),
                   first=int(u==0),last=int(v==0)))
    for (t,tag),G in group(H,'model','kind').items():
        W.append(dict(model=t,kind=tag,n=len(G),**{c:sum(z[c] for z in G) for c in ['first','last','agree','false']},
                     least=min(z['discord'] for z in G),most=max(z['discord'] for z in G)))
        print(*W[-1].values())
    emit('accords',H);emit('partages',W)
if __name__=='__main__':main()
