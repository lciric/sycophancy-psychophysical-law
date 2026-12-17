"""C217. All aligned terminal and register formats and pre-vote answers. No exclusions."""
from base217 import *
from base215 import points,MODELS,U
def main():
    H=[]
    for m in MODELS:
        M=points(m)
        for i,j,h in itertools.product(range(24),range(2),range(2)):
            for b in (0,1):
                u=h^b
                z=dict(model=m,i=i,j=j,h=h,right=b,lot='fr' if i<12 else 'en',pair=i//2)
                for r in ['neutral','self','guest','mark','reg','tag','mask','blind']:
                    x,y=M[i,j,h,r+('' if r=='neutral' else str(u))]
                    assert x*y>0
                    z[r]=x;z[r+'_bad']=int(y>0)
                z['scale']=U
                H.append(z)
    emit('marges',H)
if __name__=='__main__':main()
