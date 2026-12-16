from mesures import *
def main():
    H=[]
    for name,X,Y in samples():
        A,d=dyadic(X)
        for t in ('common','odd'):
            z=sorted((bounds(A,Y,c,t),c) for c in itertools.combinations(range(36),2))
            u=[sum(x<k for x,c in z) for k in [10,40,80,100,150,300,1000,math.inf]]
            print(name,t,*u)
            H.extend(dict(bank=name,mode=t,k=str(x),value=fmt(x),pair=pack(c)) for x,c in z if x!=math.inf)
    write('cibles',H)
if __name__=='__main__':main()
