"""Prove necessary alternatives on Smol 83. No numerical optimality of the potentials is needed."""
from explorer import *
def main():
    key,X,Y=next(z for z in samples() if z[0]=='smol_adam_83_36')
    A,d=dyadic(X)
    H=[]
    for K in (Q(100),Q(3510489,26741)):
        n,C=walk(A,Y,K)
        if K==100:assert C==[(25,29)]
        for c in C:
            H.append(dict(bank=key,cap=str(K),cycle=pack(c),threshold=str(bounds(A,Y,c,'common'))))
    write('oblige',H)
if __name__=='__main__':main()
