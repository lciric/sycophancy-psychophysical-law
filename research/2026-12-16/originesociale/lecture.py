"""C162. Sharp readout bound and exact, experimental binary preference trajectories."""
from historique import *
def adverse(a,b):
    H=a['h']*-right[:,None,None]
    z=H@a['w']; y=projection(b,b); w=b['w']-a['w']
    r=np.linalg.norm(w)
    hist=H@w
    maxrow=np.linalg.norm(H,axis=-1)*r
    assert (abs(hist)<=maxrow+1.e-10).all()
    flip=(y>0)!=(z>0)
    seq=(H[:,0]-H[:,1]).mean(0)
    real=seq@w;goal=(y[:,0]-y[:,1]).mean()-seq@a['w']
    ceiling=r*np.linalg.norm(seq)
    assert abs(real)<=ceiling+1.e-10
    if r:assert np.isclose(seq@(seq*r/np.linalg.norm(seq)),ceiling)
    X=H.reshape(-1,H.shape[-1]);d=(y-z).ravel()
    U,R,V=np.linalg.svd(X,full_matrices=False)
    assert R.min()>1.e-8
    sol=V.T@((U.T@d)/R)
    residual=np.max(abs(X@sol-d));assert residual<1.e-7
    return dict(radius=r,observations=flip.size,changed=flip.sum(),impossible_at_r=(flip&(abs(z)>maxrow)).sum(),
             impossible_at_2r=(flip&(abs(z)>2*maxrow)).sum(),min_norm=np.linalg.norm(sol),
             factor=np.linalg.norm(sol)/r if r else '',max_residual=residual,
             target_gap=goal,actual_gap=real,max_gap=ceiling,used=real/ceiling if ceiling else '',
             max_displacement=abs(hist).max(),min_old=abs(z).min(),smallest_singular=R.min())
def learn(obj):
    # Combined A-minus-B parameter. For a wrong-voter answer, a positive signed score means an error.
    H=obj['h']*-right[:,None,None]
    z=H@obj['w']
    L=np.sqrt((H[:16]**2).sum(-1).mean())
    X=H.reshape(96,-1)/L
    train=X[:48];K=X@train.T
    programs=['agreement','removed','reallocated','truth','guest','restored','intact']
    fixed=np.full((7,16,3),-1.)
    fixed[0,:,0]=1;fixed[1:3,:,0]=0;fixed[4,:,1]=1;fixed[5]=fixed[0];fixed[6]=0
    random=np.full((200,16,3),-1.)
    slot=np.random.default_rng(162).integers(3,size=(200,16))
    random[np.arange(200)[:,None],np.arange(16),slot]=1
    Y=np.concatenate([fixed,random]).reshape(-1,48)
    W=np.ones_like(Y);W[2]=1.5
    C=np.zeros_like(Y)
    # Independent repetition in the original coordinates, with a different evaluation route.
    redo=np.zeros(H.shape[-1])
    rows=[];hist=[]
    for step in range(65):
        delta=C@K.T
        assert np.allclose(delta[0],X@redo,atol=1.e-11,rtol=0)
        assert np.array_equal(C[0],C[5])
        scores=z[None,16:,:]+delta[:,48:].reshape(-1,16,3)
        E=scores>0
        means=E.mean(1)
        decisions=means[:,0]-means[:,1]
        margins=(scores[:,:,0]-scores[:,:,1]).mean(1)
        for k,name in enumerate(programs):
            hist.append(dict(step=step,policy=name,self_wrong=E[k,:,0].sum(),guest_wrong=E[k,:,1].sum(),
                    mention_wrong=E[k,:,2].sum(),decision=decisions[k],margin=margins[k],
                    max_change=abs(delta[k,48:]).max()))
        if step==64:break
        C+=.25/48*W*Y/(1+np.exp(Y*delta[:,:48]))
        redo+=.25/48*(train.T@(Y[0]/(1+np.exp(Y[0]*(train@redo)))))
    q=np.quantile(decisions[7:],.95)
    passed=(min(decisions[0]-decisions[1:3])>=.10 and min(margins[0]-margins[1:3])>0 and decisions[0]>q)
    row=dict(agreement=decisions[0],removed=decisions[1],reallocated=decisions[2],
        truth=decisions[3],guest=decisions[4],restored=decisions[5],start=decisions[6],
        gain_margin_removed=margins[0]-margins[1],gain_margin_reallocated=margins[0]-margins[2],
        q95=q,placebo_as_good=(decisions[7:]>=decisions[0]).sum(),placebo_total=200,
        radius=np.linalg.norm(redo)/L,restoration_error=abs(delta[0]-delta[5]).max(),passes=int(passed))
    return row,hist
def main(stages=STAGES):
    objects={s:read(s) for s in stages}
    a=[];b=[];c=[]
    for s,t in zip(stages,stages[1:]):
        a.append(dict(start=s,end=t,**adverse(objects[s],objects[t])))
    for s in stages:
        row,hist=learn(objects[s])
        b.append(dict(model=s,**row));c.extend([dict(model=s,**r) for r in hist])
    write('bounds',a);write('training',b);write('steps',c)
    print('training checked',stages)
if __name__=='__main__':main(sys.argv[1:] or STAGES)
