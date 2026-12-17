"""C213. Exploratory grid. Later certify the interval, not this grid."""
from commun213 import *
import numpy as np
def profile(G,j,part,m,B):
    c,x=np.array(clean(G,j,part,m)).T
    return (np.tanh(np.outer(B,x*(.5/U)))@c)
def main():
    H=[]
    B=2.**np.linspace(-14,15,29*1000+1)
    for l,G in decks().items():
        for j in (0,1,2):
            for part in ('both','harm'):
                Y=profile(G,j,part,'math',B)
                X=profile(G,j,part,'sft',B)
                assert np.all(Y>X)
                def scan(d):
                    for i in range(1,4101):
                        Z=Y[:-i]-X[i:] if d>0 else Y[i:]-X[:-i]
                        if np.min(Z)<=0:
                            k=int(np.argmin(Z))
                            return rnd(2**(d*i/1000)),rnd(B[k if d>0 else k+i]),rnd(Z[k])
                    return '', '', ''
                a,b,c=scan(-1);e,f,g=scan(1)
                H.append(dict(lang=l,role=j,part=part,low=a,beta1=b,gap1=c,high=e,beta2=f,gap2=g))
                print(l,j,part,a,b,e,f,flush=True)
    emit('temperature',H)
if __name__=='__main__':main()
