"""Which derivative intervals can ever lower a rival cycle gap?"""
from gains import *
def events(A,Y,mode):
    X=np.array(A);Z=np.array(Y)
    levels=sorted(set([0]+[abs(v) if mode=='odd' else v for x in A for v in x]))
    k=np.array(levels[1:])[:,None,None]
    if mode=='odd':h=np.sign(X)*(abs(X)>=k)
    else:h=(X>=k).astype('int64')
    M=h@Z.T
    D=(np.diagonal(M,axis1=-2,axis2=-1)[:,:,None]-M)//2
    return levels,D
def selected(A,Y,mode):
    levels,D=events(A,Y,mode)
    negative=np.concatenate([~test(d) for d in np.array_split(D,8) if len(d)])
    return levels,D,list(map(int,np.flatnonzero(negative)))
def main():
    H=[]
    for key,X,Y in samples():
        A,d=dyadic(X)
        for t in ('common','odd'):
            z,B,I=selected(A,Y,t)
            H.append(dict(bank=key,mode=t,n=len(z)-1,active=len(I),groups=sum(j-1 not in I for j in I),
                 length=fmt(sum(z[i+1]-z[i] for i in I)/d),indices=pack(I)))
            if 'adam' in key:print(*list(H[-1].values())[:-1])
    write('coupures',H)
if __name__=='__main__':main()
