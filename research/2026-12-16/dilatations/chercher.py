"""Search by a forced core and complete by maximum violations."""
from rationnel import *
from joindre import extension
def main():
    dataset={k:(*dyadic(X),Y) for k,X,Y in samples()}
    d,X=grid(dataset,'odd')
    C=list(core('odd'))+[('pythia_sgd_31_36',8,30),('pythia_sgd_83_36',18,32)]
    K=Q(6874181,13432)
    for n in [None]+[(z['bank'],*parse(z['selected'])) for z in read('uniques') if z['mode']=='odd' and z['bank'] not in {k for k,i,j in C}]:
        y=C+([n] if n else [])
        _,_,low,hi,w=solve(sums(X,'odd',y)[1])
        print(n,low,fmt(low),fmt(hi),w)
    z,trials=extension(X,'odd',{k:[i,j] for k,i,j in C},K+Q(1,10**5))
    print(trials,z[0] if z else None)
    if z:
        a,b=exact(X,d,'odd',[(k,*v) for k,v in z[0].items()],K)
        print(b)
if __name__=='__main__':main()
