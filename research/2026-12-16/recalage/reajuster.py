"""C217. Refit all sixteen columns of the remaining transpositions without reusing the reference slopes."""
from base217 import *
from optim import proposals
def main():
    H=[]
    R=group(read('ouverts'),'model','face')
    for (t,k),X,Z,Y in tables():
        for r in R.get((str(t),str(k)),[]):
            i,j=int(r['i']),int(r['j'])
            W=Z.copy();W[i],W[j]=W[j],W[i]
            for a,x in enumerate(zip(*X)):
                H.append(dict(model=t,face=k,i=i,j=j,column=a,**proposals(W,x)))
    emit('libres',H)
if __name__=='__main__':main()
