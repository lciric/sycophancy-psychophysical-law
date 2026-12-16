"""Directly construct intersecting observations, compare to recorded or candidate thresholds."""
from jeu import *
def common(rows,K,odd):
    S=[shape(v,odd) for v in rows]
    assert len({s for s,g in S})==1
    sig=S[0][0]
    gaps=[max(x) for x in zip(*(g for s,g in S))]
    cum=[0]+list(itertools.accumulate(gaps))
    observed=[cum[i]-cum[sig[9]] for i in sig[:9]]
    if odd:observed=[a*s for a,s in zip(observed,sig[10:])]
    for x in rows:
        a=[(0,0)]+list(zip(x,observed))
        if odd:a+=[(-u,-v) for u,v in a.copy()]
        for (u,y),(v,z) in itertools.combinations(sorted(a),2):
            assert v-u<=z-y<=K*(v-u)
    return observed
def main():
    H=[]
    for key,X,Y in samples():
        A,d=dyadic(X)
        for odd in (0,1):
            t=analyse(A,odd)
            if t['classes']==1:
                k=Q(t['simultaneous'])
                y=common(A,k,odd)
                assert any(v>0 for v in y) or any(v<0 for v in y)
                H.append(dict(bank=key,odd=odd,unit=d,price=str(k),lines=pack(range(36)),point=pack(y)))
            if key=='smol_sgd_83_36':
                k=Q(31378,9383)
                for c in SIMPLE+EXTRA:
                    y=common([A[i] for i in c],k,odd)
                    H.append(dict(bank=key,odd=odd,unit=d,price=str(k),lines=pack(c),point=pack(y)))
            if key=='pythia_sgd_31_36' and odd:
                k=Q(34,25)
                for c in [[8,35,10],[8,35,30]]:
                    y=common([A[i] for i in c],k,odd)
                    H.append(dict(bank=key,odd=odd,unit=d,price=str(k),lines=pack(c),point=pack(y)))
    print('representatives',len(H))
    write('temoins',H)
if __name__=='__main__':main()
