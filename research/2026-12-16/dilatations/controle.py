"""Audit row ranks exactly and transfer the common scale obtained on a different seed."""
from mesures import *
def ordinal(x):
    v=x+[0]
    z=[sum((t<u)-(t>u) for t in v) for u in v]
    return [t-z[-1] for t in z[:-1]]
def status(G):
    return 'strict' if exact_check(G,True) else ('tie' if exact_check(G) else 'beaten')
def main():
    R=[];H=[]
    for key,X,Y in samples():
        A,d=dyadic(X)
        raw=status(score(A,Y))
        assert raw=='strict'
        v=status(score([ordinal(x) for x in A],Y))
        R.append(dict(bank=key,raw=raw,order=v))
        for mode,seed in [('common','31'),('common','83'),('odd','83')]:
            Z=[r for r in read('commun') if r['mode']==mode and r['seed']==seed]
            P=[r for r in read('pentes') if r['mode']==mode and r['seed']==seed]
            assert len(Z)==6 and P
            h=Z[0];unit=int(h['unit']);q=int(h['scale'])
            assert unit%d==0
            k=Q(h['high'])+Q(1,100000)
            def value(t):
                x=t*(unit//d)
                if mode=='odd':x=abs(x)
                e=0
                for a in P:
                    u,v=int(a['start']),int(a['end'])
                    e+=int(a['step'])*(min(max(x,u),v)-min(max(0,u),v))
                z=x*q*k.denominator+e*(k.numerator-k.denominator)
                return -z if mode=='odd' and t<0 else z
            V=[[value(a) for a in x] for x in A]
            g=status(score(V,Y));held=key.split('_')[2]!=seed
            if not held:assert g=='beaten'
            H.append(dict(bank=key,mode=mode,learned=seed,K=fmt(k),other=int(held),state=g))
    print(Counter(r['order'] for r in R if 'adam' in r['bank']))
    print(Counter((z['mode'],z['learned'],z['state']) for z in H if z['other']))
    write('controle',R);write('transfert',H)
if __name__=='__main__':main()
