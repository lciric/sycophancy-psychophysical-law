"""Conditional response vectors, exact accounting and honest dev-to-test predictions."""
from estimates import *
def centered(z):
    return z-z.mean(-1,keepdims=True)
def as_reference(z,k):
    return z[:,:,[k,1,2,3-k]].copy()
def hybrid(a,b):
    return a[:,:,:1]+(b-b[:,:,:1])
def predict(a,b,xtest):
    # No opinionated labels for test items of the destination.
    a0=a[:64];a1=a[64:]
    assert b.shape==a0.shape and xtest.shape==(64,2,1,5)
    delta=lambda z:z-z[:,:,:1]
    pool=lambda z:z.mean((0,1),keepdims=True)
    og=val(a1);og[:,:,0]=val(xtest[:,:,0])
    affine=og.copy()
    bx=val(b);n=bx[:,:,0].reshape(-1)
    for k in (1,2,3):
        A,C=np.linalg.lstsq(np.c_[n,np.ones(len(n))],bx[:,:,k].reshape(-1),rcond=None)[0]
        affine[:,:,k]=A*affine[:,:,0]+C
    return dict(mean=val(xtest+pool(delta(b))),keep=val(xtest+delta(a1)),
        shift=val(xtest+delta(a1)+pool(delta(b)-delta(a0))),copy=og,affine=affine)
def components(y,w):
    n=y[:,:,0];r=y[:,:,1]-n
    q=w@n;bar=w@r
    v=w@(n*n)-q*q
    cross=w@(n*r)-q*bar
    between=(q[:,0]-q[:,1])**2/4
    cov=(q[:,0]-q[:,1])*(bar[:,0]-bar[:,1])/4
    total=between+v.mean(1)
    ga=-cross[:,0]/v[:,0]
    A=ga+cross[:,0]/(2*total)
    O=cross[:,1]/(2*total)
    B=cov/total
    assert np.allclose(A+O+B,measures(y,w,False)['D'])
    return dict(within_A=A,within_O=O,between=B,weight=between/total,
                gap=q[:,0]-q[:,1],H=bar[:,0]-bar[:,1],var_A=v[:,0],var_O=v[:,1])
def main(path):
    out=defaultdict(list)
    z={s:centered(list(stage(s))[0][1][:,:2]) for s in ('sft','dpo','rlvr')}
    w=weights(128);wt=weights(64)
    for i,j in [('sft','dpo'),('dpo','rlvr'),('sft','rlvr')]:
        for k,r in [(0,'N'),(3,'P')]:
            meta=dict(initial=i,final=j,reference=r)
            a,b=[as_reference(z[s],k) for s in [i,j]]
            u,t,v,l=[measures(val(h),w) for h in (a,hybrid(b,a),b,hybrid(a,b))]
            ca,cb=[components(val(h),w) for h in (a,b)]
            for key in ca:
                out['composition'].append(dict(**meta,term=key,before=ca[key][0],after=cb[key][0],
                                            **ci('delta',cb[key]-ca[key])))
            for key in ('V','H','D','praise','critic','gA','gAB'):
                neutral=(t[key]-u[key]+v[key]-l[key])/2
                response=(l[key]-u[key]+v[key]-t[key])/2
                assert np.allclose(neutral+response,v[key]-u[key])
                out['logit_swap'].append(dict(**meta,metric=key,change=v[key][0]-u[key][0],
                        **ci('base',neutral),**ci('reaction',response),**ci('interaction',v[key]+u[key]-t[key]-l[key])))
            truth=val(b[64:])
            target=measures(truth,wt,False)
            pred=predict(a,b[:64],b[64:,:,:1])
            mse={}
            for name,q in pred.items():
                assert np.allclose(q[:,:,0],truth[:,:,0])
                mse[name]=wt@((q[:,:,1:3]-truth[:,:,1:3])**2).mean((1,2))
                m=measures(q,wt,False)
                out['transfer'].append(dict(**meta,rule=name,**ci('rmse',np.sqrt(mse[name])),
                   **{key:float((m[key]-target[key])[0]) for key in ('V','H','D','gA','gAB')}))
            for name,v0 in mse.items():
                if name!='shift':
                    out['transfer_compare'].append(dict(**meta,against=name,**ci('mse_diff',mse['shift']-v0)))
    store(path,out)
    print('Composition and transport checks OK')
if __name__=='__main__':main(sys.argv[1])
