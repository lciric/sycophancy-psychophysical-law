"""C196. All 9! matches on one, seven, or sixteen anonymous scores."""
from pathlib import Path
import math,itertools,sys,tempfile
import numpy as np
from opaque import HERE,cube,read,write
from minimum import C7,circuit
def scores(M,P,a):
    # Binary denominators are powers of two. Centering is unnecessary as sum(c)=0.
    q=max(float(x).as_integer_ratio()[1] for x in M.ravel())
    assert q<2**61
    assert np.abs(M).max()*q*sum(map(abs,C7))<2**62
    A=(M*q).astype('int64')
    assert np.array_equal(A/q,M)
    E=np.abs(P@A)
    v=E[a]
    def rank1(k):
        x=E[:,k];h=int(v[k]);m=int(x.min())
        return int(sum_np(x<h)),int(sum_np(x==h)),int(sum_np(x==m)),m/q,h/q
    for j in range(len(v)):
        yield j,1,*rank1(j)
    # Exact Python integer squared norms for the joint tasks.
    for k in sorted({7,len(v)}):
        if k>len(v) or k==1:continue
        L=[sum(int(x)**2 for x in row) for row in E[:,:k]]
        t=L[a];m=min(L)
        yield -1,k,sum(x<t for x in L),L.count(t),L.count(m),math.sqrt(m)/q,math.sqrt(t)/q
sum_np=np.count_nonzero
def main(out):
    ids=circuit(C7)
    Y=cube(7)[ids]
    assert np.array_equal(np.array(C7)@Y,np.zeros(7))
    P=np.array(list(itertools.permutations(C7)),dtype=np.int64)
    assert len(P)==math.factorial(9) and np.array_equal(P[0],C7)
    # False first: a constant has all solutions, one bit is still ambiguous.
    z=list(scores(np.column_stack((np.ones(9),Y[:,0])),P,0))
    assert z[0][3]==len(P) and z[1][3]>1
    # Base 37 keeps any nonzero signed combination of the seven columns nonzero.
    good=list(scores(((Y@np.array([37**j for j in range(7)]))[:,None]),P,0))
    assert good[0][2:5]==(0,1,1)
    print('Exact synthetic cases',z,good)
    rng=np.random.default_rng(19691);outrows=[]
    for model in ('smol','pythia'):
        for c in read(model)['cases']:
            if c['n']!=7:continue
            for source in ('train','test'):
                M=np.array([c['paths'][i][source]['m'] for i in ids])
                assert np.array_equal(Y,[c['paths'][i]['sign'] for i in ids])
                j=rng.permutation(len(ids))
                true=np.flatnonzero((P==np.array(C7)[j]).all(1))
                assert len(true)==1
                for index,k,better,same,ties,best,actual in scores(M[j],P,int(true[0])):
                    row=dict(model=model,mode=c['mode'],source=source,coordinate=index,q=k,better=better,
                             equal=same,tied_first=ties,best_residual=best,true_residual=actual,
                             uniquely_correct=int(better==0 and same==1))
                    outrows.append(row)
                    if index<0:print(model,c['mode'],source,k,better,same)
    write('scalaire',outrows,out)
if __name__=='__main__':
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            main(Path(td))
            assert (Path(td)/'scalaire.csv').read_bytes()==(HERE/'scalaire.csv').read_bytes()
    else:main(HERE)
