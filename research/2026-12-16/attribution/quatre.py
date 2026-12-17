"""C210. Sharp affine catalogue radius from four uncalibrated scalar readings."""
from une import *
from operator import itemgetter
def ball(x,y):
    # z_i = w*x_i - (1-w)*y_i. Minimize its range by enumerating breakpoints.
    d=[a+b for a,b in zip(x,y)]
    W=[F(0),F(1)]+[(y[j]-y[i])/(d[j]-d[i]) for i,j in itertools.combinations(range(len(x)),2)]
    def test(w):
        z=[w*a-b for a,b in zip(d,y)]
        return (max(z)-min(z))/2,w,z
    e,w,z=min(map(test,W))
    assert 0<w<1
    t=(min(z)+max(z))/2
    # Explicit perturbations of each original reading yield one observation.
    P=[a+t-u for a,u in zip(x,z)]
    Q=[a+u-t for a,u in zip(y,z)]
    assert max(abs(a-b) for a,b in zip(P,x))<=e and max(abs(a-b) for a,b in zip(Q,y))<=e
    assert all(w*a-(1-w)*b==t for a,b in zip(P,Q))
    return e,w,t
def label(J):
    return tuple(code(i,j) for i,j in itertools.combinations(J,2))
def main():
    x=[F(0),F(1,3),F(1)]
    y=[F(0),F(1,2),F(1)]
    assert ball(x,y)[0]==F(1,24)
    assert label([1,8,2,11])!=label([1,2,8,11])
    V=data0()[:2];L=[];sep=F(1)
    for b,v in enumerate(V):
        t=sorted(range(len(v)),key=v.__getitem__)
        sep=min(sep,F(min(v[j]-v[i] for i,j in zip(t,t[1:])),v[t[-1]]-v[t[0]]))
        for i,j,k in itertools.combinations(t,3):
            u=v[j]-v[i];d=v[k]-v[i]
            L.append((u/d,u,d,encode(b,i,k,j)))
    L.sort(key=itemgetter(0))
    assert all(L[i][1]*L[i-1][2]>=L[i-1][1]*L[i][2] for i in range(1,len(L)))
    print('ordered',len(L),sep,flush=True)
    def unpack(a,j,k):
        b,i,l,_=decode(a<<7);v=V[b]
        return b,[i,j,k,l],[F(v[h]-v[i],v[l]-v[i]) for h in [i,j,k,l]]
    for power in (22,20,18):
        den=1<<power
        assert F(1,den)<sep
        links=[];lo=0
        for hi,(_,a,d,p) in enumerate(L):
            while (a*L[lo][2]-d*L[lo][1])*den>d*L[lo][2]:lo+=1
            for z in range(lo,hi):
                q=L[z][3];u,v=sorted((p,q))
                assert (u>>7)<(v>>7)
                links.append((((u>>7)<<15)|(v>>7))<<14|((u&127)<<7)|(v&127))
        links.sort()
        best=log=F(2);n=m=0;out={}
        for A,group0 in itertools.groupby(links,key=lambda a:a>>14):
            J=[((r>>7)&127,r&127) for r in group0]
            if len(J)<2:continue
            u,v=A>>15,A&32767
            for (j,h),(k,l) in itertools.combinations(J,2):
                b,I,x=unpack(u,j,k);c,H,y=unpack(v,h,l)
                assert j!=k and h!=l and (x[1]<x[2])==(y[1]<y[2])
                if x[1]>x[2]:
                    for a in [x,I,y,H]:a[1],a[2]=a[2],a[1]
                n+=1
                if label(I)==label(H):continue
                m+=1
                delta=max(abs(xi-yi) for xi,yi in zip(x,y))
                assert delta<=F(1,den)
                e,w,t=ball(x,y)
                assert delta/4<=e<=delta/2
                for name,val,old in [('source',e,best),('log',delta/2,log)]:
                    if val>=old:continue
                    out[name]=dict(rule=name,bank1=b,ids1=' '.join(map(str,I)),bank2=c,ids2=' '.join(map(str,H)),
                        first=' '.join(map(str,label(I))),second=' '.join(map(str,label(H))),
                        x=' '.join(map(str,x)),y=' '.join(map(str,y)),delta=str(delta),w=str(w),offset=str(t),
                        source=str(e),log=str(delta/2))
                best=min(best,e);log=min(log,delta/2)
        print(power,len(links),n,m,best,log,flush=True)
        if max(4*best,2*log)<=F(1,den):break
    assert 0<best and 0<log and max(4*best,2*log)<=F(1,den)
    gap3=F(39,327984959012)
    R=[dict(quartets=2*math.comb(128,4),pairs=len(links),near=n,conflicts=m,cut=str(F(1,den)),sep=str(sep),
         source=str(best),log=str(log),gain_source=rnd(4*best/gap3),gain_log=rnd(2*log/gap3))]
    write('quatre',R);write('adversaires',list(out.values()));print(R)
if __name__=='__main__':main()
