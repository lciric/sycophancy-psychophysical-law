"""Sharp worst-case mean number of correct labels, with repetition permitted on the prediction side."""
from boites import *
ONE=[0,1,2,3,4,11,12,13,14,20,22,23,24,26,30]
HALF=[6,10,17,25,28]
SIMPLE=[[0,8,18,32],[1],[2],[3,7],[4,16,19],[5,9,22,27],[24],[12],[11,33,35],[13],[14],[15,20],[23],[26],[30]]
EXTRA=[[25,28]]+2*[[6,10,29,34],[28,6,29,34],[10,17,21,31],[17,25,21,31]]
def mask(a):return sum(1<<i for i in a)
def is_clique(t,V):
    return all(t&V[i]==t for i in digits(t))
def is_stable(t,V):
    return all(t&V[i]==1<<i for i in digits(t))
def adj(E,k,closed=True):
    V=[1<<i for i in range(36)]
    for q,g in E.items():
        if q<k or (closed and q==k):
            for i,j in g:
                V[i]|=1<<j;V[j]|=1<<i
    return V
def half(V,W):
    assert len(ONE)==15 and len(HALF)==5
    assert all(not (V[i] & mask(ONE+HALF) ^ (1<<i)) for i in ONE)
    assert not any(is_clique(mask(c),V) for c in itertools.combinations(HALF,3))
    assert all(is_clique(mask(c),W) for c in SIMPLE+EXTRA)
    rows=[a for a in SIMPLE for _ in a]+EXTRA
    assert len(rows)==36 and all(len(set(a))==len(a) for a in rows)
    # P[column,label] uniform on the indicated set. Bistochastic, hence a mixture of bijections.
    assert all(sum(Q(1,len(a)) for a in rows if i in a)==1 for i in range(36))
    assert sum(Q(1,len(a)) for a in rows)==Q(35,2)
    assert independent(W).bit_count()==17
    return Q(35,2)
def main():
    H=[]
    for key,X,Y in samples():
        A,d=dyadic(X)
        for odd in (0,1):
            E=graph(A,odd)
            R=[r for r in read('frontiere') if r['bank']==key and int(r['odd'])==odd]
            assert Q(R[0]['threshold'])==1
            for i,r in enumerate(R):
                lo=Q(r['threshold']);hi=Q(R[i+1]['threshold']) if i+1<len(R) else math.inf
                assert hi>lo
                W=adj(E,lo);V=adj(E,hi,False)
                t=int(r['points'])
                if not is_stable(t,V):t=independent(V)
                assert is_stable(t,V) and t.bit_count()==int(r['packing'])
                c=parse(r['partition'])
                assert len(c)==int(r['colors']) and all(is_clique(u,W) for u in c)
                assert sorted(i for u in c for i in digits(u))==list(range(36))
                if len(c)==t.bit_count():p=Q(len(c))
                else:
                    assert key=='smol_sgd_83_36' and (lo,hi)==(Q(31378,9383),Q(31378,8803))
                    p=half(V,W)
                H.append(dict(bank=key,odd=odd,lo=str(lo),hi=str(hi),correct=str(p),stable=t,groups=r['partition']))
    assert len(H)==len(read('frontiere'))==387
    print(len(H),'certified plateaux',sum(z['correct']=='35/2' for z in H),'fractional')
    write('jeu',H)
if __name__=='__main__':main()
