"""Fractional packing upper/lower experiment for single-item loss, before enforcing a permutation on predictions."""
from boites import *
import numpy as np
from scipy.optimize import linprog
def instance(A,k):
    n=len(A)
    V=[1<<i for i in range(n)]
    for q,P in graph(A,0).items():
        if q<=k:
            for i,j in P:V[i]|=1<<j;V[j]|=1<<i
    return V
def main():
    key,X,Y=next(r for r in samples() if r[0]=='smol_sgd_83_36')
    A,d=dyadic(X)
    for k in (Q(31378,9383),Q(7,2),Q(31378,8803)-Q(1,10**9)):
        V=instance(A,k);C=cliques(V)
        F=np.array([[float(t>>i&1) for i in range(36)] for t in C])
        a=linprog(-np.ones(36),A_ub=F,b_ub=np.ones(len(C)),method='highs-ds')
        print(str(k),len(C),a.fun,[(i,v) for i,v in enumerate(a.x) if v])
        print([(list(digits(i)),v) for i,v in zip(C,-a.ineqlin.marginals) if v])
if __name__=='__main__':main()
