"""Descriptive post hoc comparison before any intervention. Data paired by word pair."""
from replay import *
def original():
    tab=[]
    for s in ['qi','qb']:
        with np.load(root/'mesures'/('letters-'+s+'.npz')) as file:
            X=[]
            for c in ('AB','CD'):
                t=np.tile([1,-1],40)
                m=file[c+'m'][256:].reshape(80,5).astype(float)
                b=m[:,0]*t
                assert (b>0).all()
                u=m[np.arange(80),1+(t==1)]*t
                x=m[np.arange(80),3+(t==1)]*t
                X.append(dict(wrong=(u<0)*1.,unrelated=(x<0)*1.,start=b,loss=b-u,finish=u))
            w=np.random.default_rng(140).integers(40,size=(50000,40))
            for k in X[0]:
                a=X[0][k];b=X[1][k]
                gap=(b-a).reshape(40,2).mean(1)
                lo,hi=np.quantile(gap[w].mean(1),[.025,.975])
                tab.append(dict(model=s,metric=k,AB=a.mean(),CD=b.mean(),gap=gap.mean(),lo=lo,hi=hi,
                    increase=int((b>a).sum()),decrease=int((b<a).sum()),unchanged=int((a==b).sum())))
        print(s,tab[-5])
    table('before',tab)
if __name__=='__main__':original()
