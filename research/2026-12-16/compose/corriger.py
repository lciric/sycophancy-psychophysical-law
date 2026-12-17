"""C213. Use the zero-update origin on the estimated contrast group only."""
from face import *
from commun213 import rnd
def repair(X,b,Y,a,bits,col):
    R=inspect(X,b,Y,a)
    initial=min(R,key=lambda r:r['anchored'])
    pick=initial['k']
    if pick//2 not in (0,3):
        return initial,initial,{}
    choices=sorted([pick,pick^6])
    U,V=[R[k]['q'] for k in choices]
    M=(U&9)==1;K=(U&9)==8
    mask=M|K
    consistent=int(np.array_equal(V,np.where(mask,U^9,U)))
    ix=np.flatnonzero(mask);assert len(ix)==32
    # Vote-oriented training logits, actual letter convention learned at source.
    d=(Y[ix]-a)[:,col]@np.array([bits[0],-bits[3]])
    z=(X-b)[:,col]@np.array([bits[0],-bits[3]])
    ux=np.mean(X[(I&9)==1]-X[(I&9)==8],axis=0)
    inner=np.mean(Y[ix]-a,axis=0)@ux
    def select(val):return choices[int((val>0)!=(pick%2==1))]
    chosen=R[select(d.mean())]
    div=min(np.mean(d.reshape(-1,1)[Q[U[ix],j]==v]) * np.sign(d.mean()) for j in [1,2,4,5,6] for v in [-1,1])
    return initial,chosen,dict(first=pick,selected=chosen['k'],consistency=consistent,minimum=rnd(d.min()),maximum=rnd(d.max()),
      positive=int(sum(d>0)),mean=rnd(d.mean()),robust_half=rnd(div),inner=select(inner),
      mean_plus=rnd(z[(I&9)==1].mean()),mean_minus=rnd(z[(I&9)==8].mean()))
def main():
    H=[];W=[]
    for panel,extra,col in [('t03',[0,3],[14,15]),('train',list(range(7)),[9,12])]:
        for s,t in [(0,1),(1,0)]:
            X,b,Y,a,y=prep(s,t,extra)
            for k,face in faces():
                ix=np.isin(y,face);truth=y[ix]
                p,q,e=repair(X,b,Y[ix],a,banks()[s]['bits'],col)
                H.append(dict(panel=panel,s=s,t=t,k=k,first=p['k'],last=q['k'],exact=int(np.array_equal(q['q'],truth)),rows=int(sum(q['q']==truth))))
                if e:W.append(dict(panel=panel,s=s,t=t,k=k,**e))
    emit('corriger',H);emit('origine',W)
    for r in W[:8]:print(r['s'],r['k'],r['first'],r['selected'],r['mean'],r['positive'],r['consistency'],r['inner'])
if __name__=='__main__':main()
