"""Adversarial slopes specific to each question. Search for short exact certificates."""
from mesures import *
from gains import grouped,test
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix
def build(Y):
    n=len(Y);m=len(Y[0])
    # unknown anchors, row potentials, independent cell bounds and common slack
    B=lil_matrix((2*n*m+n*(n-1),m+n+n*m+1))
    u=0
    for i in range(n):
        for j in range(n):
            if i==j:continue
            for k,(a,b) in enumerate(zip(Y[i],Y[j])):
                if a!=b:B[u,m+n+i*m+k]=-1
            B[u,m+i]+=1;B[u,m+j]-=1
            B[u,-1]=1;u+=1
    return B,u
def lp(X,Y,k):
    n,m=len(Y),len(Y[0]);B,u=build(Y);b=np.zeros(B.shape[0])
    for i in range(n):
        for j in range(m):
            for r in (1.,float(k)):
                B[u,m+n+i*m+j]=1;B[u,j]=r*Y[i][j]
                b[u]=r*Y[i][j]*X[i][j];u+=1
    cost=np.zeros(B.shape[1]);cost[-1]=-1
    fit=linprog(cost,A_ub=B.tocsr(),b_ub=b,bounds=(None,None),method='highs-ds')
    assert fit.success
    return fit.x[:m],fit.x[-1]
def centered(A,Y,k,v):
    # v and A are on same integer grid.
    p,q=k.numerator,k.denominator
    Z=[[min(p*y*(u-t),q*y*(u-t)) for y,u,t in zip(row,x,v)] for row,x in zip(Y,A)]
    return [[sum(a for a,r,s in zip(z,u,w) if r!=s) for w in Y] for z,u in zip(Z,Y)]
def witness(A,Y,k):
    d=max(abs(v) for x in A for v in x)
    a,slack=lp(np.array(A)/d,Y,k)
    for h in (1,1024,2**24):
        v=[round(j*d*h) for j in a]
        if exact_check(centered([[u*h for u in row] for row in A],Y,k,v)):return h,v,slack
    return 0,[],slack
def main():
    H=[]
    for key,X,Y in samples():
        A,d=dyadic(X)
        k0=Q(next(r['minimum'] for r in read('gains') if r['bank']==key))
        cg=parse(next(r['cycle'] for r in read('gains') if r['bank']==key))
        k=min(k0,bounds(A,Y,cg,'column'))
        h,v,z=witness(A,Y,k)
        print(key,fmt(k),h,fmt(z))
        H.append(dict(bank=key,cap=str(k),cycle=pack(cg),anchor=pack(v),factor=h,slack=fmt(z)))
    write('centres',H)
if __name__=='__main__':main()
