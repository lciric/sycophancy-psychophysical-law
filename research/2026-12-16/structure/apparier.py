"""C215. Generate certificates for the finite collection of sublists of size at most eight."""
from petits import *
from recherche import solve
def main():
    H=[]
    for n,(m,B,width,i,G,R) in enumerate(bundles()):
        A=build(G,B);proof=[]
        for size in range(len(R),0,-1):
            found=False
            for Q0 in itertools.combinations(R,size):
                if any(k=='dual' and set(known)<=set(Q0) for k,known,_ in proof):continue
                k,T,v=solve(A,list(Q0));proof.append((k,T,v))
                H.append(dict(n=n,kind=k,cards=' '.join(map(str,T)),values=' '.join(map(str,v))))
                if k=='primal':found=True;break
            if found:break
        verify_bundle(A,R,proof)
    emit('locaux',H)
    import petits
    petits.main()
if __name__=='__main__':main()
