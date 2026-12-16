"""C171. Endpoint-only observations and controlled full-network interventions. NumPy only."""
from pathlib import Path
import numpy as np,csv,sys,json,hashlib
root=Path(__file__).parent
def read(k):return json.loads((root/'mesures'/(k+'.json')).read_bytes())
def write(name,data):
    if not data:return
    with (root/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        cols=list(dict.fromkeys(k for row in data for k in row))
        w=csv.DictWriter(f,fieldnames=cols,lineterminator='\n');w.writeheader()
        for row in data:
            w.writerow({k:f'{x:.10g}' if isinstance(x,(float,np.floating)) else x for k,x in row.items()})
Z=np.array([[1-2*(i>>j&1) for j in range(7)] for i in range(128)])
def code(y):return ((y<0).astype(int)@(2**np.arange(7))).astype(int)
def nearest(x,m):
    return ((x[:,None]-m[None])**2).sum(2).argmin(1)
def prediction(x,y,coeff):
    M=coeff[1:];b=coeff[0]
    if np.linalg.matrix_rank(M)==7:
        Y=(x-b)@np.linalg.pinv(M)
    else:Y=(x-b)@np.linalg.pinv(M)
    return np.where(Y>=0,1,-1)
def load(model,allrows=True):
    a=read('network-'+model);b=read('all-'+model) if allrows else None
    if b:
        for key in ['model','revision','train','test','train_ids','test_ids','base','initial','params','tensors']:assert a[key]==b[key],key
    for i,c in enumerate(a['cases']):
        rows=c['paths']+(b['cases'][i]['paths'] if b else [])
        if b:
            for k in ['opt','lr','steps']:assert c[k]==b['cases'][i][k]
        y=np.array([p['sign'] for p in rows])
        assert len(np.unique(y,axis=0))==len(y)==(128 if b else 24)
        assert np.array_equal(y[:8].T@y[:8],8*np.eye(7)) and (y[:8].sum(0)==0).all()
        m=np.array([p['test']['m'] for p in rows])
        x=np.array(a['base']['m'])
        t=np.array([p['test']['t'] for p in rows])
        ab=np.isin(t,a['ids'])
        assert np.all(t[ab]==np.where(m>0,*a['ids'])[ab])
        u=m-x
        yield c['opt'],y,x,u,t,dict(params=a['params'],tensors=a['tensors'],min_tensors=min(p['changed'] for p in rows),
           steps=c['steps'],lr=c['lr'],free_letters=ab.sum(),total=t.size,mean_mass=np.mean([p['test']['p'] for p in rows]),
           loss0=np.mean([p['loss'][0] for p in rows]),loss_last=np.mean([p['loss'][-1] for p in rows]))
def measure(y,x,u,group):
    train=y[:8];a=u[:8];X=np.c_[np.ones(8),train];assert np.array_equal(X.T@X,np.eye(8)*8)
    coeff=X.T@a/8
    test=y[group];actual=u[group]
    b=coeff[0];M=coeff[1:]
    fitted=b+test@M
    p=prediction(actual,test,coeff)
    exact=Z[nearest(actual,b+Z@M)]
    nn=train[nearest(actual,a)]
    h=(test@train.T).argmax(1)
    near=a[h]
    # Remove the item dimension. The bias model can allocate the same eight histories to all 16 readings.
    scalar=b+((test@M).mean(1,keepdims=True))
    reduced=Z[nearest((actual-b).mean(1,keepdims=True),(Z@M).mean(1,keepdims=True))]
    letters=(x+u>=0).astype(float)
    beta=X.T@letters[:8]/8
    binary=prediction(letters[group],test,beta)
    lookup=Z[nearest(letters[group],(x+b+Z@M>=0).astype(float))]
    mean_err=abs(actual-b).mean()
    d=abs(fitted-actual)
    hit=lambda v:(v==test).mean()
    pred_ids=code(p)
    # A matched permutation of the 8 reference histories. Refit all columns. The random target
    # identities do not affect the frozen model, so a no-refit placebo must instead permute target labels.
    rng=np.random.default_rng(171)
    rand=[];frozen=[];random_mae=[]
    for j in range(200):
        order=rng.permutation(8)
        m1=X.T@a[order]/8
        rand.append(hit(prediction(actual,test,m1)))
        frozen.append((p==test[rng.permutation(len(test))]).mean())
        random_mae.append(abs(actual-m1[0]-test@m1[1:]).mean())
    passes=(hit(p)>=.9 and d.mean()<=.5*mean_err and d.mean()<min(abs(near-actual).mean(),abs(scalar-actual).mean(),np.quantile(random_mae,.05)) and
            hit(p)>max(hit(nn),hit(reduced),np.quantile(rand,.95),np.quantile(frozen,.95)))
    # A different threshold can hold for each card. Count grid changes and out-of-alphabet explicitly in load().
    flips=(x>=0)!=(x+actual>=0);guess=(x>=0)!=(x+fitted>=0)
    return dict(n=len(test),bits=hit(p),entire=(p==test).all(1).sum(),nearest_code=hit(exact),closest_train=hit(nn),
        common_bias=hit(reduced),letters=hit(binary),letters_oracle=hit(lookup),mae=d.mean(),constant=mean_err,
        ratio=d.mean()/mean_err,near=abs(near-actual).mean(),common=abs(scalar-actual).mean(),rank=np.linalg.matrix_rank(M),
        min_sign=np.min(((actual-b)@np.linalg.pinv(M))*test),permuted95=np.quantile(rand,.95),
        fixed95=np.quantile(frozen,.95),permuted_as_good=sum(v>=hit(p) for v in rand),passes=int(passes),
        true_flips=flips.sum(),recognized=(flips&guess).sum(),false_alarm=(~flips&guess).sum()),p,exact,fitted
def finite(y,x,u,t):
    order=np.argsort(code(y));z=y[order];assert np.array_equal(z,Z)
    v=u[order];m=x+v
    D=np.max(abs(v[:,None]-v[None]),axis=2)
    D[np.diag_indices(128)]=np.inf
    i,j=np.unravel_index(D.argmin(),D.shape)
    pairs=[]
    for name,q in [('choice',m>=0),('top_token',t[order])]+[('digits'+str(k),v.round(k)) for k in range(6)]:
        _,idx,counts=np.unique(q,axis=0,return_counts=True,return_inverse=True)
        idx=idx.reshape(-1)
        good=sum(np.maximum((z[idx==g]>0).sum(0),(z[idx==g]<0).sum(0)).sum() for g in range(len(counts)))
        pairs.append(dict(observation=name,distinct=len(counts),max_class=max(counts),upper_exact=len(counts)/128,upper_bits=good/896))
    b=y[:8].T@u[:8]/8
    intercept=u[:8].mean(0)
    R=np.linalg.pinv(b)
    err=v-intercept-z@b
    bound=np.max(abs(err@R))
    radius=min(np.min((z*((v-intercept)@R)).min(0)/abs(R).sum(0)),1.e15)
    sep=abs((z[:,None]-z[None])@b).max(2)
    sep[np.diag_indices(len(z))]=np.inf
    return dict(separation=D[i,j],radius=D[i,j]/2,pair_a=i,pair_b=j,forecast_separation=sep.min(),
        error_max=abs(err).max(),projected_max=bound,linear_radius=radius,linear_certified=int(radius>0),norm_R=abs(R).sum(0).max()),pairs
def main(samples=('pythia','smol'),allrows=True):
    perf=[];info=[];detail=[];cert=[];coll=[]
    for s in samples:
        for opt,y,x,u,t,meta in load(s,allrows):
            info.append(dict(name=s,mode=opt,**meta))
            for label,g in [('announced',slice(8,24))]+([('extra',slice(24,None)),('unseen',slice(8,None))] if allrows else []):
                score,p,q,est=measure(y,x,u,g)
                perf.append(dict(name=s,mode=opt,sample=label,**score))
                if label=='unseen':
                    for r,a,b,c,d in zip(y[g],p,q,est,u[g]):
                        detail.append(dict(name=s,mode=opt,history=code(r),linear=code(a),closest=code(b),
                            right=(a==r).sum(),mae=abs(c-d).mean()))
            if allrows:
                row,table=finite(y,x,u,t)
                cert.append(dict(name=s,mode=opt,**row))
                coll.extend(dict(name=s,mode=opt,**r) for r in table)
    for name,r in zip(['full','config','histories','radius','collisions'],[perf,info,detail,cert,coll]):write(name,r)
    print([(a['name'],a['mode'],a['sample'],a['bits'],a['entire'],a['passes']) for a in perf])
if __name__=='__main__':main()
