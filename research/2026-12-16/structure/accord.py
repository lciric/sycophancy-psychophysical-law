"""C215. Arbitrary common monotone scales over a collection of presentations. Integer-only verification."""
from effets import *
def build(G,both):
    # Gap after an observed value, coefficients equal the sums to its right.
    n=len(G);W=defaultdict(lambda:defaultdict(lambda:[0]*n))
    for k,(key,x,y) in enumerate(G):
        for i,c in enumerate(S[2]):
            W[0][x[i]] [k]-=c
            W[both][y[i]][k]+=c
    A=[]
    for _,H in sorted(W.items()):
        s=[0]*n
        for t in sorted(H):
            s=[a-b for a,b in zip(s,H[t])]
            if any(s):A.append(tuple(s))
        assert not any(s)
    # Merge identical directions. Every original positive gap can be recovered by splitting its total equally.
    return list(dict.fromkeys(A))
def check(A,R,kind,w):
    if kind=='dual':
        assert len(w)==len(R)
        v=[sum(t*q[i] for i,t in zip(R,w)) for q in A]
        assert min(v)>=0 and max(v)>0
    else:
        assert kind=='primal' and len(w)==len(A) and min(w)>0
        assert all(sum(x*q[i] for x,q in zip(w,A))==0 for i in R)
def groups215():
    for m in MODELS:
        for B in [1,0]:
            G=[(k,x,y) for k,x,y in edges() if k['m']==m and k['axis']=='evidence']
            bad=[i for i,(k,x,y) in enumerate(G) if (cross(x,y,2) if B else shared(x,y))]
            for i,(k,x,y) in enumerate(G):
                v=[a[0] for a in build([(k,x,y)],B)]
                assert (i in bad)==(min(v)>=0 or max(v)<=0)
            yield m,B,G,bad
def main():
    H=fetch('certificats');W=[]
    for m,B,G,bad in groups215():
        A=build(G,B)
        rows=[z for z in H if z['m']==m and int(z['separate'])==B]
        keep=set(range(len(G)))-set(bad)
        sets=[];primal=0
        for z in rows:
            R=list(map(int,z['cards'].split()));w=list(map(int,z['values'].split()))
            assert len(set(R))==len(R) and set(R)<=keep
            check(A,R,z['type'],w)
            if z['type']=='dual':
                assert all(w)
                if z['use']=='lower':
                    assert not any(set(R)&s for s in sets)
                    sets.append(set(R))
            else:
                primal=max(primal,len(R))
        assert primal
        W.append(dict(model=m,separate=B,n=len(G),local=len(bad),forced=' '.join(map(str,bad)),extra=len(sets),
                lower=len(bad)+len(sets),upper=len(G)-primal,columns=len(A)))
    emit('echelles',W)
if __name__=='__main__':main()
