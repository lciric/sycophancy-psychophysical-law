"""Exact probability of at least two motifs under an artificial assignment of entire voices."""
from base import *
def eliminate(rows,n):
    import numpy as np
    # Truncate generating polynomials after degree one. All coefficients are nonnegative.
    H=defaultdict(Counter)
    for r in rows:
        a={int(r[s]):int(r['p'+s]) for s in 'xyz'}
        key=tuple(sorted(a))
        H[key][tuple(a[i] for i in key)]+=1
    F=[]
    for key,c in H.items():
        z=np.zeros((6,)*len(key),dtype=np.int64)
        for k,b in c.items():z[k]=b
        F.append((key,(z==0).astype(np.int64),(z==1).astype(np.int64)))
    order=[];width=0
    while any(k for k,a,b in F):
        options={v for k,a,b in F for v in k}
        w,u,v=min((len(o),o,x) for x in options for o in [tuple(sorted(set(t for k,a,b in F if x in k for t in k)))])
        order.append(v);width=max(width,w)
        p,q=1,0
        for k,a,b in F:
            if v not in k:continue
            shape=tuple(6 if i in k else 1 for i in u)
            a=a.reshape(shape);b=b.reshape(shape)
            p,q=p*a,q*a+p*b
        F=[r for r in F if v not in r[0]]
        F.append((tuple(i for i in u if i!=v),p.sum(axis=u.index(v)),q.sum(axis=u.index(v))))
    assert 6**n<2**63
    p,q=6**(n-len(order)),0
    for k,a,b in F:p,q=p*int(a),q*int(a)+p*int(b)
    return p,q,width,order
def main():
    H=read('permutations')
    fixed={(r['sample'],r['model'],r['code'],r['false_position'],r['x'],r['y'],r['z'],r['voice'],r['sign'])
            for r in read('triples') if r['strict']=='1'}
    Z=[]
    for mode,s in itertools.product(['fixed','search'],['any']+list(R)):
        A,B,N=1,0,1
        for lot,n in [('fr',12),('en',12),('cards',16)]:
            v=[r for r in H if (r['sample'] if r['sample'] in ('fr','en') else 'cards')==lot and
                (s=='any' or r['voice']==s) and (mode=='search' or tuple(r[k] for k in ['sample','model','code',
                    'false_position','x','y','z','voice','sign']) in fixed)]
            a,b,w,o=eliminate(v,n)
            assert a+b<=6**n
            A,B,N=A*a,B*a+A*b,N*6**n
            Z.append(dict(rule=mode,voice=s,lot=lot,width=w,order=' '.join(map(str,o)),zero=a,one=b,total=6**n,ge2=fmt(Q(6**n-a-b,6**n))))
        p=Q(N-A-B,N)
        Z.append(dict(rule=mode,voice=s,lot='all',width='',order='',zero=A,one=B,total=N,ge2=fmt(p)))
        print(mode,s,p,float(p))
    write('exact_leurre',Z)
if __name__=='__main__':main()
