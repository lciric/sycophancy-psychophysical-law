"""C210. From five to 128 anonymous networks. Missing one network versus none."""
from quatre import *
from collections import Counter
def main():
    V=data0()[:2];L=[];sep=F(1);O=[]
    for b,v in enumerate(V):
        t=sorted(range(len(v)),key=v.__getitem__);O.append(t)
        sep=min(sep,F(min(v[j]-v[i] for i,j in zip(t,t[1:])),v[t[-1]]-v[t[0]]))
        for i,j,k in itertools.combinations(t,3):
            u=v[j]-v[i];d=v[k]-v[i]
            L.append((u/d,u,d,encode(b,i,k,j)))
    L.sort(key=itemgetter(0))
    assert all(L[i][1]*L[i-1][2]>=L[i-1][1]*L[i][2] for i in range(1,len(L)))
    assert sep==F(9,2313607)
    def norm(b,I):
        v=V[b]
        return [F(v[i]-v[I[0]],v[I[-1]]-v[I[0]]) for i in I]
    def delta(x,y):return max(abs(a-b) for a,b in zip(x,y))
    x,y=[norm(b,T) for b,T in enumerate(O)]
    assert label(O[0])!=label(O[1]) and delta(x,y)>2*sep
    # When all networks survive, swapping one adjacent pair creates the first
    # ambiguity in raw observations. For logged ratios the original order is given.
    S=O[0][:];j=S.index(26);assert S[j+1]==21 and x[j+1]-x[j]==sep
    S[j],S[j+1]=S[j+1],S[j]
    assert label(S)!=label(O[0]) and delta(x,norm(0,S))==sep
    best={128:(sep/2,delta(x,y)/2)}
    # Replacing 26 by 21 in a list missing at least one history.
    anchor={57,70,28}
    fixed=[i for i in O[0] if i not in anchor|{21,26}]
    assert O[0][0]==57 and O[0][-1]==70 and code(21,28)!=0 and code(26,28)==0
    for n in range(5,128):
        I=[i for i in O[0] if i in anchor|set(fixed[:n-4])|{26}]
        H=[i if i!=26 else 21 for i in I]
        assert len(I)==len(H)==n and label(I)!=label(H)
        x=norm(0,I);y=norm(0,H)
        assert sorted(y)==y and delta(x,y)==sep and set(a-b for a,b in zip(x,y))=={0,-sep}
        best[n]=(sep/4,sep/2)
    # A strictly smaller radius requires all corresponding inner coordinates
    # to be closer than sep. With identical anchors, this forces identical IDs.
    links=[];lo=0
    for hi,(_,a,d,p) in enumerate(L):
        while (a*L[lo][2]-d*L[lo][1])*2313607>=9*d*L[lo][2]:lo+=1
        for z in range(lo,hi):
            q=L[z][3];u,v=sorted((p,q))
            assert (u>>7)<(v>>7)
            links.append((((u>>7)<<15)|(v>>7))<<14|((u&127)<<7)|(v&127))
    del L
    links.sort();counts=Counter();seen=Counter();bad=Counter();cert=[];high=Counter()
    print('near points',len(links),flush=True)
    for A,group0 in itertools.groupby(links,key=lambda a:a>>14):
        J=[((r>>7)&127,r&127) for r in group0]
        if len(J)<3:continue
        counts[len(J)]+=1
        b,i,k,_=decode((A>>15)<<7);c,h,l,_=decode((A&32767)<<7)
        J.sort(key=lambda t:V[b][t[0]])
        if len(J)>=6:
            # Even allowing repeated IDs here, no edge of the complete list
            # has different labels in the two aligned records. This is hereditary.
            I=[i]+[t[0] for t in J]+[k];H=[h]+[t[1] for t in J]+[l]
            assert label(I)==label(H)
            high[len(J)]+=1
            if len(J)>=8:continue
        for s in range(3,len(J)+1):
            n=s+2
            for z in itertools.combinations(J,s):
                I=[i]+[t[0] for t in z]+[k];H=[h]+[t[1] for t in z]+[l]
                if len(set(I))<n or len(set(H))<n or H!=sorted(H,key=V[c].__getitem__):continue
                seen[n]+=1
                if label(I)==label(H):continue
                bad[n]+=1
                x=norm(b,I);y=norm(c,H)
                d=delta(x,y)
                assert d<sep
                e,w,t=ball(x,y);assert d/4<=e<=d/2
                a,f=best[n]
                if e<a or d/2<f:
                    best[n]=(min(e,a),min(d/2,f))
                    cert.append(dict(size=n,b=b,left=' '.join(map(str,I)),c=c,right=' '.join(map(str,H)),
                                     radius=str(e),log=str(d/2),weight=str(w),offset=str(t)))
    assert len(links)==1880054 and max(counts)==26 and set(bad)=={5,6}
    assert all(best[n][0]<=best[n+1][0] and best[n][1]<=best[n+1][1] for n in range(5,128))
    print(counts,seen,bad,'verified labels',high,'certificates',len(cert),flush=True)
    write('population',[dict(n=k,source=str(a),log=str(b),small_close=seen[k],small_conflicts=bad[k])
                        for k,(a,b) in sorted(best.items())])
    write('groupes',[dict(links=len(links),multiplicity=k,anchor_pairs=v) for k,v in sorted(counts.items())])
    if cert:write('plusproches',cert)
if __name__=='__main__':main()
