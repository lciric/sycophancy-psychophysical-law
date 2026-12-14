"""Prediction on JFLEG test after fitting on dev only. Fixed designs and grouped CV."""
from core import *
from collections import defaultdict
states='AOMS'
single=['line','logit','spline','knn']
def matrix(z,k,ids):
    a=read(z)
    return (np.stack([a[t]['N'][ids] for t in states],axis=1),
            np.stack([a[t][k][ids] for t in states],axis=1),
            np.stack([prob(z[t]['N'][ids]) for t in states],axis=1))
def regress(x,y,u,ridge=0):
    # intercept is column zero
    if ridge:
        b=np.linalg.solve(x.T@x + np.diag([0]+[ridge]*(x.shape[1]-1)),x.T@y)
    else:b=np.linalg.lstsq(x,y,rcond=None)[0]
    return np.clip(u@b,1,5)
def line(x,y,u):
    return regress(np.c_[np.ones(x.size),x],y,np.c_[np.ones(u.size),u])
def pw(x):
    return np.c_[np.ones(x.size),x,np.maximum(0,x[:,None]-np.arange(1.25,5,.25))]
def logistic(x,y,u):
    def link(t):return np.log((t-1+1e-5)/(5-t+1e-5))
    a,b=np.linalg.lstsq(np.c_[np.ones(x.size),link(x)],link(y),rcond=None)[0]
    return 1+4/(1+np.exp(-np.clip(a+b*link(u),-60,60)))
def knn(x,y,u):
    d=np.sum((u[:,None,:]-x[None,:,:])**2,axis=-1)
    return y[np.argsort(d,axis=1,kind='stable')[:,:12]].mean(1)
def predict(data,tr,te):
    X,Y,P=data
    x=X[tr].ravel();y=Y[tr].ravel();u=X[te].ravel()
    p=P[tr].reshape(-1,5);q=P[te].reshape(-1,5)
    def state(j):return np.tile(np.eye(4)[None,:,1:],(len(j),1,1)).reshape(-1,3)
    b,d=state(tr),state(te)
    def add(a):return np.c_[np.ones(len(a)),a[:,:4]]
    r={'line':line(x,y,u),'logit':logistic(x,y,u),'spline':regress(pw(x),y,pw(u),.01),
       'knn':knn(x[:,None],y,u[:,None]),'prob':regress(add(p),y,add(q),.01),
       'knn_prob':knn(p,y,q),'state':np.column_stack([line(X[tr,j],Y[tr,j],X[te,j]) for j in range(4)]),
       'spline_state':regress(np.c_[pw(x),b],y,np.c_[pw(u),d],.01),
       'prob_state':regress(np.c_[add(p),b],y,np.c_[add(q),d],.01)}
    return {k:v.reshape(-1,4) for k,v in r.items()}
def fit(data):
    _,Y,_=data
    dev=np.arange(64);test=dev+64
    cost=defaultdict(float)
    for i in range(8):
        it=dev%8==i;held=dev[it];tr=dev[~it]
        for k,r in predict(data,tr,held).items():cost[k]+=np.mean((Y[held]-r)**2)/8.
    b=min(single,key=lambda k:cost[k])
    q=min(['prob','knn_prob'],key=lambda k:cost[k])
    pred=predict(data,dev,test)
    return pred,cost,b,q
def sample(name,z,out):
    w=weights([64],18736,20000)
    for arm in 'ECPFD':
        data=matrix(z,arm,np.arange(128))
        pred,cost,b,q=fit(data)
        X,Y,_=data
        x=X[64:];y=Y[64:]
        # Previsibilité de chaque item, toutes méthodes, pour inspection de la perte.
        for i in range(64):
            for j,t in enumerate(states):
                out['pred_'+name+'_'+arm].append(dict(group=64+i,text_state=t,X=x[i,j],Y=y[i,j],**{k:v[i,j] for k,v in pred.items()}))
        for keep in ['AOMS','AOM','AS','A','O','M','S']:
            cols=[states.index(t) for t in keep]
            meta=dict(model=name,arm=arm,scope=keep,choice_X=b,choice_probs=q)
            err={k:(r-y)[:,cols] for k,r in pred.items()}
            sq={k:w@(v*v).mean(1) for k,v in err.items()}
            for k,v in err.items():
                ref={'spline_state':'spline','prob_state':'prob','state':'line','knn_prob':'knn'}.get(k,b)
                out['risque'].append(dict(**meta,method=k,cv_all=cost[k],mse=sq[k][0],mae=abs(v).mean(),bias=v.mean(),
                    gain_vs_X=1-sq[k][0]/sq[b][0],**ci('diff_vs_X',sq[b]-sq[k],2),
                    **ci('diff_vs_probs',sq[q]-sq[k],2),ref=ref,**ci('diff_ref',sq[ref]-sq[k],2)))
        # Extrapolation d'une droite apprise sur A puis appliquée à tous les états.
        for j,t in enumerate(states):
            r=line(X[:64,0],Y[:64,0],x[:,j])
            diff=y[:,j]-r
            out['transport'].append(dict(model=name,arm=arm,state=t,x_train_min=X[:64,0].min(),x_train_max=X[:64,0].max(),
                inside=int(sum((x[:,j]>=X[:64,0].min())&(x[:,j]<=X[:64,0].max()))),
                **ci('Y_minus_pred',w@diff,2),rmse=np.sqrt(np.mean(diff**2)),mae=abs(diff).mean()))
def verify_fit():
    # Held-out outcomes must have no influence on any prediction or selection.
    rng=np.random.default_rng(426)
    x=rng.uniform(1,5,(128,4));p=rng.dirichlet(np.ones(5),(128,4));y=1+.6*x
    v=fit((x,y,p));y[64:]=rng.uniform(1,5,(64,4));r=fit((x,y,p))
    assert v[1:]==r[1:] and all(np.array_equal(v[0][k],r[0][k]) for k in r[0])
    assert np.allclose(v[0]['line'],1+.6*x[64:])
    assert np.allclose(v[0]['state'],v[0]['line'])
    y=1+.5*x+np.arange(4)[None,:]*.25
    r=fit((x,y,p))
    assert np.allclose(r[0]['state'],y[64:]) and not np.allclose(r[0]['line'],y[64:])
if __name__=='__main__':
    verify_fit();out=defaultdict(list)
    for name in sys.argv[2:] or ['rlvr','qwen']:sample(name,load_new(name)[0],out)
    for k,row in out.items():save(Path(sys.argv[1])/('jf_'+k+'.csv'),row)
    print('Prediction checks OK')
