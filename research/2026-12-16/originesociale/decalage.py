"""C164. Can any increasing recalibration turn one historical panel into another?
One threshold is necessary and sufficient in the binary task. Exploratory, all labels known."""
from historique import *
def frontier(x,y):
    # All constant shifts on raw A-B scores, including both constant choices. Group exact ties.
    v,ia=np.unique(x,return_inverse=True)
    pos=np.bincount(ia,weights=y>0);neg=np.bincount(ia,weights=y<0)
    # A above threshold. A false positive is an A chosen when the observed answer is B.
    errs=np.r_[0,np.cumsum(pos)]+np.r_[np.cumsum(neg[::-1])[::-1],0]
    t=np.r_[v[0]-1,(v[1:]+v[:-1])/2,v[-1]+1]
    if ((np.where(x>=0,1,-1)!=y).sum()==errs.min()):c=0.
    else:
        ids=np.where(errs==errs.min())[0]
        c=t[ids[np.argmin(abs(t[ids]))]]
    assert ((np.where(x>=c,1,-1)!=y).sum()==errs.min())
    return c,int(errs.min())
def cover(x,y):
    # Match disjoint inversions. Each contradicts an increasing single threshold.
    low=sorted(np.flatnonzero(y>0),key=lambda j:x[j])
    high=sorted(np.flatnonzero(y<0),key=lambda j:x[j])
    pairs=[]
    q=0
    for i in low:
        while q<len(high) and x[high[q]]<x[i]:q+=1
        if q==len(high):break
        pairs.append((i,high[q]))
        q+=1
    assert len(pairs)==frontier(x,y)[1]
    return pairs
def count(base,pred,y):
    flip=base!=y
    return dict(n=y.size,events=flip.sum(),recovered=(flip&(pred==y)).sum(),false_alarm=(~flip&(pred!=y)).sum(),
      miss=(pred!=y).sum(),**stat(flip.astype(int)-(pred!=y).astype(int)))
def test(a,b):
    _,v,x,_=get('matrix',a);_,y,m,_=get('matrix',b)
    v=v[:,:17];x=x[:,:17];y=y[:,:17];m=m[:,:17]
    assert v.all() and y.all() and ((v*x)>0).all() and ((y*m)>0).all()
    # literal A minus B, then scores favouring the designated letter. No knowledge of correctness needed.
    fav=np.column_stack([np.ones(32),np.tile(np.stack([first,-first],1),(1,8))])
    label=np.array([-1]+[i//2 for i in range(16)])
    res=[];witness=[];prospect=[]
    for rule,sgn,g in [('A-B',np.ones_like(x),np.zeros(17)),('voter',fav,label==-1),
                       ('frame',fav,label),('frame_AB',np.ones_like(x),label)]:
        u=x*sgn;t=y*sgn
        best=np.zeros_like(y);cv=best.copy();group=best.copy()
        for k in np.unique(g):
            j=np.where(g==k)[0]
            uu=u[:,j].ravel();tt=t[:,j].ravel()
            theta,n=frontier(uu,tt)
            best[:,j]=sgn[:,j]*np.where(u[:,j]>=theta,1,-1)
            assert (best[:,j]!=y[:,j]).sum()==n
            for lo,hi in cover(uu,tt):
                witness.append(dict(rule=rule,group=int(k),card_plus=lo//len(j),col_plus=j[lo%len(j)],
                    card_minus=hi//len(j),col_minus=j[hi%len(j)],low=uu[lo],high=uu[hi],gap=uu[hi]-uu[lo]))
            for fold,cases in [(ix,cv),(ix//8,group)]:
                for z in np.unique(fold):
                    dev=fold!=z
                    cut,_=frontier(u[dev][:,j].ravel(),t[dev][:,j].ravel())
                    ij=np.ix_(~dev,j)
                    cases[ij]=sgn[ij]*np.where(u[ij]>=cut,1,-1)
        for tag,pred in [('oracle',best),('omit_card',cv),('omit_names',group)]:
            res.append(dict(rule=rule,selection=tag,**count(v,pred,y)))
        for i,k in zip(*np.where((v!=y)|(cv!=v))):
            prospect.append(dict(rule=rule,item=i,col=k,frame='neutral' if k==0 else F[(k-1)//2],
               old=x[i,k],new=m[i,k],truth=right[i],observed=y[i,k],prediction=cv[i,k],prediction_names=group[i,k]))
    return res,witness,prospect
def main(stages=STAGES):
    for n in range(1,10):
        for code in range(2**n):
            v=np.arange(n)//2-1;y=1-2*(code>>np.arange(n)&1)
            cover(v,y)
    result=[[],[],[]]
    for a,b in list(zip(stages,stages[1:]))+([('sft','rlvr'),('dpo','rlvr')] if len(stages)==4 else []):
        for d,rows in zip(result,test(a,b)):
            d.extend([dict(start=a,end=b,**r) for r in rows])
    for n,rows in zip(['shift','inversions','shift_cases'],result):write(n,rows)
if __name__=='__main__':main(sys.argv[1:] or STAGES)
