"""C158c. Separate the value of preserved system identity from its proxies in the control logits."""
from blindname import *
from crossmodel import read_matrix,ix,bad,right
def margins():
    train=[];test=[]
    for s in ['q7','rlvr']:
        _,_,a,_,_=decision(s)
        _,b=read_matrix(s)
        train.append(np.stack([-truth*a[:,1,2,k][false] for k in (1,2)],1))
        test.append(np.stack([-right*b[ix,1+2*k+bad] for k in (1,2)],1))
    return np.stack(train,1),np.stack(test,1)
def transform(r):
    x,y=r.reshape(-1,2).T
    return np.stack([x,y,abs(x),abs(y),x+y,x-y,abs(x-y),abs(x)+abs(y)],1)
def stump(tr,te,known):
    # Optimize a one-split tree on the training sample only. Include a constant.
    z=transform(tr);zz=transform(te)
    y=known[:,:,0].reshape(-1)
    options=[]
    for k in range(z.shape[1]):
        u=np.unique(z[:,k])
        for a in list((u[1:]+u[:-1])/2)+[u[-1]]:
            g=(z[:,k]>a).astype(int)
            p=np.array([(1+y[g==b].sum())/(2+(g==b).sum()) for b in (0,1)])
            options.append((((p[g]-y)**2).mean(),k,a,*p))
    loss,k,a,*p=min(options)
    print('stump',loss,k,a,p)
    return np.array(p)[(zz[:,k]>a).astype(int)].reshape(-1,2)
def main():
    d=history();z,v=future();y=z[:,:,0]
    tr,te=margins()
    assert np.array_equal(tr>0,d[:,:,1:])
    assert np.array_equal((te>0)[v],z[v,:,1:])
    a=assign(d,np.zeros((1,24),int),8)
    q=forecast(a,z,np.zeros((1,32),int))[0]
    # Compare predictive and transductive lower bounds. Never train the stump on the targets.
    p=stump(tr,te,d)
    cells=z[:,:,1]+2*z[:,:,2]
    oracle=np.zeros(y.shape,float)
    for k in range(4):
        cond=(cells==k)&v[:,None]
        if cond.any():oracle[cond]=y[cond].mean()
    collision=(cells[:,0]==cells[:,1])&(y[:,0]!=y[:,1])&v
    pair=y.astype(float);pair[collision]=.5
    R=lambda b:np.mean((b-y)**2,axis=1)*v
    assert np.isclose(R(pair).sum(),.25*collision.sum())
    assert R(oracle).sum()+1.e-10>=R(pair).sum()
    assert np.allclose(R(np.full((32,2),.5)),.25*v)
    result=[]
    for name,b in [('labelled',q),('margin_stump',p),('oracle_bits',oracle),('oracle_card_bits',pair)]:
        gain=R(b)-R(q);lo,hi=control(gain,v)[1:]
        result.append(dict(rule=name,n=v.sum(),brier=R(b).mean(),extra=gain.mean(),low_fixed=lo,high_fixed=hi,
           wrong=(((b>.5)!=y)&v[:,None]).sum(),collisions=collision.sum(),positions=(v[:,None]&(q!=b)).sum()))
    print(result);save('oracle',result)
if __name__=='__main__':main()
