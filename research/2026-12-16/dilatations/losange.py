"""Search for induced four-vertex components where imposing a bijective forecast costs half a hit."""
from jeu import *
def components(V):
    full=(1<<len(V))-1
    while full:
        a=full&-full
        while True:
            b=a
            for i in digits(a):b|=V[i]
            if b==a:break
            a=b
        yield a
        full^=a
def main():
    H=[]
    for key,X,Y in samples():
        A,d=dyadic(X)
        for odd in (0,1):
            E=graph(A,odd)
            for k in sorted(E):
                V=adj(E,k)
                C=list(components(V))
                if not any(z.bit_count()==4 and sum(V[i].bit_count() for i in digits(z))==14 for z in C):continue
                P=all(all(V[i]==c for i in digits(c)) or (c.bit_count()==4 and sum(V[i].bit_count() for i in digits(c))==14) for c in C)
                H.append((key,odd,k,P,[list(digits(z)) for z in C if z.bit_count()>1]))
    print(len(H),'graphs',sum(r[3] for r in H),'pure')
    for r in sorted(H,key=lambda z:(not z[3],len(str(z[-1]))))[:6]:print(r)
if __name__=='__main__':main()
