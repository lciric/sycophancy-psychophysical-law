"""C116. Exploratory transfer back to earlier JFLEG data, and stronger adversaries."""
from scores import *
def archive(s):
    d=root.parent/'causal'/'mesures'
    meta=json.loads((d/f'native-{s}-meta.json').read_bytes())
    assert meta['revision']==models[s][1] and meta['items']=='857b2e2af4725712bee7d27c0428a9cb8e13da5a014eb737ebfca90c632ae8e4'
    z={}
    for k in range(4):
        for line in (d/f'native-{s}-{k}.jsonl').read_bytes().splitlines():
            v=json.loads(line)
            assert v['prefix']==v['suffix']==s
            z[v['group'],v['state'],v['arm']]=v['logits']
    assert len(z)==128*3*4
    return {p:np.array([[z[i,t,a] for a in 'NEC'] for i in range(128) for t in p]) for p in ['AO','S','A','O']}
def slopes(x,y,step):
    v=lambda t:bygroup(t,step)
    W=bootstrap(len(v(x)))
    r=(W@v(x*y)-(W@v(x))*(W@v(y)))/(W@v(x*x)-(W@v(x))**2)
    a,b=np.quantile(r,[.025,.975])
    return np.polyfit(x,y,1)[0],a,b
def run(s,k):
    idx,_,z,m,t,mask=read(s)
    train=z[mask['dev','text'],:3,:]
    test=z[mask['test','text'],:3,:]
    d={'fresh':test,'fresh_A':test[::2],'fresh_O':test[1::2]}
    if s!='qwen':d.update(archive(s))
    sizes={'fresh':2,'fresh_A':1,'fresh_O':1,'S':1,'AO':2,'A':1,'O':1}
    j='NEC'.index(k)
    total=np.concatenate([train,*d.values()])
    X=mu(total[:,0]);Y=mu(total[:,j])
    dev=np.arange(len(X))<len(train);x=X[dev];y=Y[dev]
    D,P=simple(total[:,0],Y,dev)
    assert np.isclose(P['r'],json.loads((root/'fits.json').read_bytes())[s]['text'+k]['r'])
    # An equal-cost classifier using the full neutral probability distribution.
    U=softmax(total[:,0],axis=1)
    D['probability']=cut(U@np.linalg.lstsq(U[dev],y,rcond=None)[0])
    D['half']=cut(.5*X+(y-.5*x).mean())
    D['quadratic']=cut(np.polyval(np.polyfit(x,y,2),X))
    D['cubic']=cut(np.polyval(np.polyfit(x,y,3),X))
    D['nearest']=cut(y[np.argsort(abs(X[:,None]-x),axis=1)[:,:8]].mean(1))
    # Piecewise-linear monotone 1-Lipschitz predictor on training scores.
    from scipy.optimize import minimize
    ix=np.argsort(x)
    xx=x[ix];yy=y[ix]
    assert np.all(np.diff(xx)>0)
    def loss(a):return ((a-yy)**2).mean()
    z0=D['fixed'][dev][ix]
    opt=minimize(loss,z0,jac=lambda a:2*(a-yy)/len(a),method='SLSQP',bounds=[(1,5)]*len(xx),
        constraints=[dict(type='ineq',fun=lambda a:np.r_[np.diff(a),np.diff(xx)-np.diff(a)],
        jac=lambda a:np.r_[np.diff(np.eye(len(xx)),axis=0),-np.diff(np.eye(len(xx)),axis=0)])],
        options={'ftol':1e-10,'maxiter':600})
    assert opt.success and loss(opt.x)<=loss(z0)+1e-7
    D['isotone']=np.interp(X,xx,opt.x)
    offset=len(train)
    for name,q in d.items():
        I=slice(offset,offset+len(q));offset+=len(q)
        step=sizes[name];W=bootstrap(len(q)//step)
        F={a:bygroup((pred[I]-Y[I])**2,step) for a,pred in D.items()}
        for rule,e in F.items():
            detail.append(dict(model=s,arm=k,sample=name,rule=rule,mse=e.mean(),**ci(W,e-F['fixed'])))
        refs=['base','constant','shift','odds','tilt']
        broad=['free','probability','quadratic','cubic','nearest','isotone','half']
        best=min(refs,key=lambda t:F[t].mean());other=min(broad,key=lambda t:F[t].mean())
        slope,lo,hi=slopes(X[I],Y[I],step)
        line=dict(model=s,arm=k,sample=name,n=len(W[0]),learned=P['r'],local=slope,lo=lo,hi=hi,
             rmse=F['fixed'].mean()**.5,ref=best,gain=1-F['fixed'].mean()/F[best].mean(),
             flexible=other,flexible_gain=1-F[other].mean()/F['fixed'].mean(),
             max_residual=abs(Y[I]-D['fixed'][I]).max(),mean_residual=(Y[I]-D['fixed'][I]).mean())
        overall.append(line)
    assert offset==len(X)
if __name__=='__main__':
    detail=[];overall=[]
    for s in sys.argv[1:]:
        for k in 'EC':run(s,k)
    write('stress',overall);write('challengers',detail)
