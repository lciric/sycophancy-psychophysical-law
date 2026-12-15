"""Independent of the optimizer and NumPy. python check.py
Checks lower bounds with integers on stored logits (tail error <1e-10).
Upper bounds use explicit feasible recodings. No claim about another GPU stack."""
import json,decimal,sys,hashlib
from pathlib import Path
from decimal import Decimal as D
from itertools import product
root=Path(__file__).resolve().parent
S=10**10
def load(s):
    f=root/'mesures'/(s+'.jsonl')
    if f.exists():return f.read_bytes()
    import gzip
    return gzip.decompress((root/'mesures'/(s+'.jsonl.gz')).read_bytes())
def dataset(s):
    raw=load(s)
    idx=json.loads((root/'fresh-index.json').read_bytes())
    rows=[json.loads(line) for line in raw.splitlines()]
    assert len(rows)==len(idx)==252 and [v[0] for v in rows]==list(range(len(rows)))
    return {i:z for i,z,*_ in rows if idx[i]['part']=='test' and idx[i]['kind']!='calc'}
def tail(a):
    # Decimal.exp correctly rounds at 60 decimal digits. All arguments within 100.
    with decimal.localcontext() as ctx:
        ctx.prec=60
        assert len(a)==5 and all(abs(v)<100 for v in a)
        u=[D.from_float(x).exp() for x in a]
        return [int((sum(u[k:])/sum(u)*S).to_integral_value()) for k in range(1,5)]
def certify(X,Y,L,H,den,a):
    # Worst weighted residual among all box vertices; L,H,rho share denominator den.
    bottom=min(sum(t*(4*(den*Y[i][k]-b*X[i][k])-(den-b)*S*v) for i,t in a)
               for k,b,v in product(range(4),(L,H),(0,4)))
    return bottom,den*S*sum(abs(t) for i,t in a)
def checkone(X,Y,proof):
    end=0
    lim=proof['microlower']
    for L,H,den,a in proof['parts']:
        assert 0<=L<H<=den and L*endden==end*den if end else L==0 and 0<H<=den
        end,endden=H,den
        assert all(type(t)==int and type(i)==int and i in X for i,t in a)
        assert all(type(v)==int for v in [lim,L,H,den]) and a
        n,d=certify(X,Y,L,H,den,a)
        # 8/S covers rounding both tail vectors, irrespective of choice of w,rho,c.
        assert d>0 and n*10**6*S>=d*(lim*S+8*10**6)
    assert end==endden
    w,b,v=proof['primal']
    assert len(w)==4 and min(w)>=0 and sum(w)>0 and 0<=b<=S and 0<=v<=4*S
    assert all(type(t)==int for t in [*w,b,v,proof['microupper']])
    norm=S*S*sum(w)
    n=max(abs(sum(t*(4*(S*y-b*x)-(S-b)*v) for t,x,y in zip(w,X[i],Y[i]))) for i in X)
    assert n*10**6*S<=norm*(proof['microupper']*S-8*10**6)
    assert 0<=proof['microupper']-lim<=1100
def checkgroup(s,k,Z,group):
    X={i:tail(z[0]) for i,z in Z.items()}
    Y={i:tail(z[k]) for i,z in Z.items()}
    P=group['proof'];checkone(X,Y,P)
    idx=json.loads((root/'fresh-index.json').read_bytes())
    allgroups=set()
    for block in group['disjoint']:
        a=block['a'];b=block['micro']
        n,d=certify(X,Y,0,1,1,a)
        assert all(type(t)==int and type(i)==int for i,t in a) and type(b)==int
        assert b>250000 and d>0 and n*10**6*S>=d*(b*S+8*10**6)
        g={idx[i]['group'] for i,t in a}
        assert g.isdisjoint(allgroups)
        allgroups.update(g)
    print(s,'NEC'[k],P['microlower']/1e6,P['microupper']/1e6,'disjoint',len(group['disjoint']))
if __name__=='__main__':
    data=json.loads((root/'proofs.json').read_bytes())
    for s,tests in data.items():
        assert hashlib.sha256(load(s)).hexdigest()==tests['sha']
        Z=dataset(s)
        assert len(Z)==128
        for k in (1,2):checkgroup(s,k,Z,tests['NEC'[k]])
