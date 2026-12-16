"""A common increasing change for all banks. A rational upper certificate for a preselected list of rivals."""
from mesures import *
from scipy.optimize import linprog
import numpy as np
def grid(dataset,mode):
    d=max(e for a,e,y in dataset.values());q={}
    knots={0}
    for key,(A,e,Y) in dataset.items():
        X=[[x*(d//e) for x in l] for l in A]
        assert d%e==0
        q[key]=(X,Y)
        knots.update(abs(x) if mode=='odd' else x for l in X for x in l)
    return d,q,sorted(knots)
def slopes(X,Y,c,L,mode):
    b=Counter()
    for x,s,j,i in cycle_terms(X,Y,c):
        if mode=='odd':s*=1 if x>=0 else -1;x=abs(x)
        b[x]+=s
    b[0]-=sum(b.values())
    w=[];z=0
    for x,y in itertools.pairwise(L):
        z-=b[x];w.append(z*(y-x))
    assert sum(w)==sum(x*s for x,s,j,i in cycle_terms(X,Y,c))
    return w
def fit(V):
    V=np.array(V,dtype=np.int64)
    g=V.sum(1)
    A=V/g[:,None]
    # Normalize by total original gap. Maximize the weakest proportional erosion.
    r=linprog(np.r_[np.zeros(len(A.T)),-1],np.c_[A,np.ones(len(A))],np.zeros(len(A)),bounds=[(0,1)]*len(A.T)+[(None,None)],method='highs-ds')
    assert r.success
    if r.fun>=0:return
    q=10**7
    z=[round(a*q) for a in r.x[:-1]]
    T=[int(a)*q for a in g]
    E=[-sum(v*int(x) for v,x in zip(z,row)) for row in V]
    if min(E)<=0:return
    lower=-r.ineqlin.marginals
    weights=[round(a*10**10) for a in lower]
    assert min(weights)>=0 and sum(weights)>0
    # Any convex combination of rows upper bounds their common proportional erosion.
    lam=[Q(a,b*sum(weights)) for a,b in zip(weights,map(int,g))]
    D=math.lcm(*(x.denominator for x in lam));l=[int(t*D) for t in lam]
    m=sum(max(0,-sum(b*int(x) for b,x in zip(l,col))) for col in V.T)
    lb=1+Q(D,m);ub=1+max(Q(a,b) for a,b in zip(T,E))
    assert lb<=ub
    return q,z,lb,ub,weights
def run(B,mode,cycles):
    d,X,L=grid(B,mode)
    V=[slopes(*X[k],cycles[k],L,mode) for k in B]
    sol=fit(V)
    if not sol:return
    q,z,lb,ub,w=sol
    return dict(unit=d,grid=L,scale=q,z=z,low=lb,high=ub,dual=w)
def main():
    dataset={k:(*dyadic(X),Y) for k,X,Y in samples()}
    G=[];H=[]
    for mode in ('common','odd'):
        cycles={k:pairs(A,Y,mode)[1] for k,(A,d,Y) in dataset.items()}
        for g in ['both','31','83']:
            B={k:v for k,v in dataset.items() if g=='both' or k.split('_')[2]==g}
            t=run(B,mode,cycles)
            if t is None:
                print(mode,g,'no solution');continue
            print(mode,g,fmt(t['low']),fmt(t['high']),sum(a>0 for a in t['z']),len(t['z']))
            for k,v in zip(B,t['dual']):
                H.append(dict(mode=mode,seed=g,bank=k,cycle=pack(cycles[k]),weight=v,unit=t['unit'],
                              scale=t['scale'],low=str(t['low']),high=str(t['high'])))
            for i,z in enumerate(t['z']):
                if z:G.append(dict(mode=mode,seed=g,start=t['grid'][i],end=t['grid'][i+1],step=z))
    if H:write('commun',H);write('pentes',G)
if __name__=='__main__':main()
