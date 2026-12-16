"""C200. Check the three expansions and the two-gap lower bound by a second exact algorithm."""
from banques import samples,np,BASE,run,write
from preuves200 import rows,Q
from puissances import gap,outcome
from bisect import bisect_left
from math import lcm

def coverage(X,Y):
    V=sorted(set(abs(v) for x in X for v in x if v))
    H=np.array(V)[:,None,None]
    J=np.sign(X).astype('int64')*(np.abs(X)>=H)
    B=(J*Y).sum(axis=2)[:,:,None]-J@Y.T
    assert np.max(abs(B))<=18
    pair=(B+B.transpose(0,2,1)).min(axis=(1,2))<0
    # Shortest walks of at most n edges from a universal zero-cost source.
    t=np.zeros((len(H),len(Y)),dtype='int64')
    for _ in range(len(Y)):
        old=t;t=np.min(B+old[:,:,None],axis=1)
    neg=(t<old).any(axis=1)
    assert np.all(~pair|neg)
    return list(map(Q,V)),list(map(int,pair))+[0],list(map(int,neg))+[0]
def lower(data):
    G=[coverage(X,Y) for k,X,Y in data if k['n']==36]
    V=sorted(set(k for l,_,_ in G for k in l))
    masks=[]
    for a,b,r in zip([Q(0)]+V[:-1],V,rows('couverture'),strict=True):
        assert a==Q(r['lo']) and b==Q(r['hi'])
        for i,k in enumerate(['pair','anycycle'],1):
            m=sum(z[i][bisect_left(z[0],b)]<<j for j,z in enumerate(G))
            assert m==int(r[k])
        masks.append(m)
    U=set(masks)
    assert len(V)==3879 and len(G)==12
    assert all((u|v)!=4095 for u in U for v in U)
    print('full set',len(V),'distinct cycle masks',len(U),'maximum coverage with one and two gaps',
          max(m.bit_count() for m in U),max((u|v).bit_count() for u in U for v in U),flush=True)

def upper(data,out):
    K=sorted((Q(r['low']),Q(r['high']),Q(r['increment'])) for r in rows('multiple'))
    assert len(K)==3 and K[0][0]>0
    assert all(a<b and q>0 for a,b,q in K)
    assert all(u[1]<=v[0] for u,v in zip(K,K[1:]))
    tab=rows('rivaux')
    h=0;R=[]
    for key,X,Y in data:
        F=[]
        for x in X:
            w=[]
            for v in x:
                t=Q(float(v));z=t
                for a,b,q in K:
                    if key["n"]==36:assert abs(t)<=a or abs(t)>=b
                    increment=q*max(0,min(1,(abs(t)-a)/(b-a)))
                    z+=increment if t>0 else -increment
                assert (v<0)==(z<0) and (v>0)==(z>0)
                w.append(z)
            F.append(w)
        d=lcm(*(q.denominator for x in F for q in x))
        A=np.array([[int(v*d) for v in x] for x in F],dtype=object)
        M=gap(A@Y.T.astype(object))
        lab,cycle=outcome(M)
        R.append(dict(**key,status=lab,cycle=' '.join(map(str,cycle))))
        if key['n']==36:
            assert lab=='beaten'
            row=tab[h];h+=1
            assert all(str(z)==row[a] for a,z in key.items())
            i,j=int(row['low_index']),int(row['high_index'])
            before=sum((Q(float(u))-Q(float(v)))*int(a-b) for u,v,a,b in zip(X[i],X[j],Y[i],Y[j]))
            assert before==Q(row['before'])>0
            assert Q(M[i][j]+M[j][i],d)==Q(row['after'])<0
    assert len(tab)==h==12
    print('strict defeats',sum(z['status']=='beaten' for z in R),'including all 12 full banks',flush=True)
    write('collectif',R,out)

def main(out):
    data=list(samples())
    lower(data)
    upper(data,out)
if __name__=='__main__':run(main,['collectif'])
