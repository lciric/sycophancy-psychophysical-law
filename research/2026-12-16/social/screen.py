"""Selection reads only the keys and the copied letters."""
import numpy as np
def select(margin,top,ids):
    M=margin.reshape(8,2,2,4,2)
    T=top.reshape(M.shape)
    sign=np.array([[1,1],[1,-1],[-1,1],[-1,-1]])
    y=np.stack([sign,sign[:,::-1]])
    G=(M*y>0)&np.isin(T,ids)
    stats=[]
    for i,z in enumerate(G):
        allcells=z.mean((0,2)) # order, role
        conflicts=z[:,:,1:3].mean((0,2))
        joint=z.all(-1).mean()
        stats.append([i,allcells.min(),conflicts.min(),z.mean(),joint])
    def grade(t):
        k,low,conf,acc,joint=t
        return (min(low,conf),acc,joint,-k)
    return max(stats,key=grade)[0],stats
