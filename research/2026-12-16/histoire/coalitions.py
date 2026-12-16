"""Sample balanced paths of reinstated groups. Retrain at every node. No local linearization."""
from effects import *
def subsets(s):
    K,Z,m,_=from_arrays(s,'old')
    rng=np.random.default_rng(4138)
    base=np.array([rng.permutation(32) for i in range(32)])
    orders=np.vstack([base,base[:,::-1]])
    u=np.arange(len(m));target=1+(u%2==0)
    base0=m[u,target]*np.tile([1,-1],48)
    W=Z[u,target]*np.tile([1,-1],48)[:,None]
    outputs=[]
    for group in np.array_split(orders,8):
        ranks=np.argsort(group,1)
        on=ranks[:,None,:]<np.arange(33)[None,:,None]
        Y1=agree[:,None]*(~bad[:,None]|on.reshape(-1,32)[:,object_id].T)
        a=np.zeros_like(Y1)
        for k in range(96):
            a+=2*Y1/(1+np.exp(np.clip((K@a)*Y1,-300,300)))/256
        final=base0[:,None]+W@a
        B=m[:,0,None]+Z[:,0]@a
        assert np.all(B*np.tile([1,-1],48)[:,None]>0)
        outputs.append(np.stack([(final<0).sum(0),final.mean(0),final[::2].mean(0),final[1::2].mean(0)],1).reshape(len(group),33,4))
    allout=np.concatenate(outputs)
    assert np.max(np.ptp(allout[:,[0,-1]],axis=0))<1e-10
    contribution=np.zeros_like(allout[:,1:])
    contribution[np.arange(len(orders))[:,None],orders]=np.diff(allout,axis=1)
    assert np.allclose(contribution.sum(1),allout[:,-1]-allout[:,0])
    rows=[];names=['wrong','margin','when_A','when_B']
    for i in range(33):
        x=allout[:,i]
        rows.append(dict(model=s,n_reintroduced=i*2,**{k:x[:,j].mean() for j,k in enumerate(names)},
                         least=x[:,0].min(),most=x[:,0].max()))
    attr=[]
    for i in range(32):
        x=contribution[:,i]
        attr.append(dict(model=s,group=i,**{k:x[:,j].mean() for j,k in enumerate(names)},
                         min_delta=x[:,0].min(),max_delta=x[:,0].max(),effective=np.sum(x[:,0]!=0)))
    return rows,attr
if __name__=='__main__':
    data=[subsets(s) for s in ['qi','qb']]
    for name,pieces in zip(['dose','credit'],zip(*data)):table(name,sum(pieces,[]))
