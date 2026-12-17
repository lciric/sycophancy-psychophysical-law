"""C212. Withhold complete identities across regimes. Fit on true labels of remaining networks."""
from petit import *
def split():
    g=np.random.default_rng(128212)
    for n in (2,8):
        for i,j in enumerate(np.array_split(g.permutation(I),n)):
            yield 'individual'+str(n),i,np.sort(j)
        for i,j in enumerate(np.array_split(g.permutation(np.where(I&9==0)[0]),n)):
            yield 'block'+str(n),i,np.sort(np.r_[j,j|1,j|8,j|9])
def evaluate(Z,y,W,b,idx):
    S=Z@W.T+b
    free=S.argmax(1);choose=idx[S[:,idx].argmax(1)]
    anonymous=match(-S)
    closed=idx[match(-S[:,idx])]
    return dict(n=len(Z),free=int(sum(free==y)),known=int(sum(choose==y)),
                partial=int(sum(anonymous==y)),complete=int(sum(closed==y)))
def main():
    H=[]
    for group0 in ['01','012']:
        for kind,num,test in split():
            train=np.setdiff1d(I,test)
            X=np.vstack([np.asarray(banks()[int(k)]['A'])[train] for k in group0])
            z=np.tile(train,len(group0))
            for tag in ('linear','two'):
                P,gap,n=optimize(X,z,tag,120)
                W=lift(tag)@P.T
                for m in group0:
                    g=np.random.default_rng(807+num)
                    y=g.permutation(test);Y=np.asarray(banks()[int(m)]['A'])[y]
                    h=evaluate(Y,y,W[:,:16],W[:,16],test)
                    H.append(dict(models='m'+group0,kind=kind,fold=num,tag=tag,target=m,fit=int(gap>0),**h))
        print(group0,'blocks done',flush=True)
    for s,t in [('01','2'),('02','1'),('12','0')]:
        X,z,*_=setup(s,'two')
        for tag in ['linear','two']:
            P,gap,n=optimize(X,z,tag,180)
            W=lift(tag)@P.T
            y=np.random.default_rng(716).permutation(I)
            h=evaluate(np.asarray(banks()[int(t)]['A'])[y],y,W[:,:16],W[:,16],I)
            H.append(dict(models='m'+s,kind='regime',fold=0,tag=tag,target=t,fit=int(gap>0),**h))
    emit('plis',H)
    T=[]
    for key,G in group(H,'models','kind','tag','target').items():
        T.append(dict(zip(('models','kind','tag','target'),key),folds=len(G),**{k:sum(r[k] for r in G) for k in ['fit','n','free','known','partial','complete']}))
    emit('transfert',T)
if __name__=='__main__':main()
