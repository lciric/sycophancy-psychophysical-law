"""What does an attraction constraint cost? Is a global shift in token logits sufficient?"""
from core import *
from prediction import matrix,fit,states
from collections import defaultdict
digits=np.arange(1.,6.)
def fixed(x,y):
    # feasible triangle in (g,intercept), vertices (0,0),(1,1),(1,5)
    v=x.var()
    if v<1e-14:raise ValueError("constant X")
    g0=1-np.mean((x-x.mean())*(y-y.mean()))/v
    b0=y.mean()-(1-g0)*x.mean()
    opts=[(1.,y.mean())]
    for c in [1.,5.]:
        u=c-x
        t=np.clip(np.sum(u*(y-x))/np.sum(u*u),0.,1.)
        opts.append((t,t*c))
    if 0<=g0<=1 and g0<=b0<=5*g0:opts.append((g0,b0))
    def mse(par):
        g,b=par
        return np.mean((y-(1-g)*x-b)**2)
    g,b=min(opts,key=mse)
    extra=mse((g,b))-mse((g0,b0))
    assert extra>=-1e-9
    return dict(g_ols=g0,intercept=b0,g_fixed=g,b_fixed=b,c_fixed=b/g if g>1e-10 else np.nan,
        mse_ols=mse((g0,b0)),mse_fixed=mse((g,b)),penalty=extra)
def tilt(p,lam):
    return prob(np.log(p)+(digits-3)*lam)@digits
def fit_tilt(p,y):
    # Average predicted score must agree with the training mean.
    lo,hi=-64.,64.
    for i in range(65):
        m=(lo+hi)/2
        if tilt(p,m).mean()<y.mean():lo=m
        else:hi=m
    assert abs(tilt(p,m).mean()-y.mean())<1.e-9
    return m
def slope(x,y):
    return 1-((x-x.mean())*(y-y.mean())).mean()/x.var()
def run(name,z,out):
    old=len(z['A']['N'])==30
    for arm in 'ECPFD' if not old else 'ECP':
        for code in (['A','AS'] if old else ['A','AS','AO','AM','AOM','AOMS']):
            x,y=[np.concatenate([score(z[t][k]) for t in code]) for k in ('N',arm)]
            out['contrainte'].append(dict(model=name,corpus='old' if old else 'jf',arm=arm,scope=code,**fixed(x,y)))
        if old:continue
        X,Y,P=matrix(z,arm,np.arange(128))
        pred,_,b,_=fit((X,Y,P))
        f=fixed(X[:64],Y[:64])
        # Training set always = 64 groups by four states per arm.
        lam=fit_tilt(P[:64],Y[:64])
        x=X[64:];y=Y[64:];p=P[64:]
        pred['fixed']=(1-f['g_fixed'])*x+f['b_fixed']
        pred['tilt']=tilt(p,lam)
        pred['plus']=np.clip(x+(Y[:64]-X[:64]).mean(),1,5)
        pred['identity']=x
        w=weights([64],18736,20000)
        for code in ['AOMS','AOM','AS','A','O','M','S']:
            js=[states.index(t) for t in code]
            er={k:r[:,js]-y[:,js] for k,r in pred.items()}
            sq={k:w@(v*v).mean(1) for k,v in er.items()}
            for k in ['fixed','tilt','plus','identity']:
                out['alternatives'].append(dict(model=name,arm=arm,scope=code,method=k,lam=lam,
                    fixed_g=f['g_fixed'],fixed_c=f['c_fixed'],g_true=slope(x[:,js],y[:,js]),g_pred=slope(x[:,js],pred[k][:,js]),
                    pred_shift=(pred[k]-x)[:,js].mean(),bias=er[k].mean(),mse=sq[k][0],
                    **ci('diff_line',sq['line']-sq[k],2),choice=b,**ci('diff_X',sq[b]-sq[k],2)))
        q=pred['tilt']-x
        for t in 'OMS':
            j=states.index(t);a=y-x
            obs=w@(a[:,0]-a[:,j]);tgap=w@(q[:,0]-q[:,j])
            out['bascule'].append(dict(model=name,arm=arm,other=t,**ci('gap',obs,2),**ci('pred',tgap,2),
                **ci('miss',obs-tgap,2),drop=slope(x[:,0],y[:,0])-slope(x[:,[0,j]],y[:,[0,j]]),
                drop_pred=slope(x[:,0],pred['tilt'][:,0])-slope(x[:,[0,j]],pred['tilt'][:,[0,j]])))
def checks():
    rng=np.random.default_rng(1284)
    for it in range(100):
        p=rng.dirichlet(np.ones(5),(50,));x=p@digits;val=rng.uniform(-2,2)
        assert np.isclose(val,fit_tilt(p,tilt(p,val)))
        y=rng.uniform(1,5,50) if it%2 else np.clip(x+rng.normal(),1.,5.)
        f=fixed(x,y);h=rng.uniform(0,1,(200,1))
        z=x[None,:]*(1-h)+h*rng.uniform(1,5,(200,1))
        assert np.min(np.mean((z-y[None,:])**2,axis=1))>=f['mse_fixed']-1.e-9
    x=np.arange(1.,4.);f=fixed(x,x+.25)
    assert np.isclose(f['penalty'],x.var()*.25**2/(x.var()+(5-x.mean())**2))
if __name__=='__main__':
    checks()
    out=defaultdict(list)
    for name in ['sft','dpo','rlvr']:run(name,load_old(name),out)
    for name in sys.argv[2:] or ['rlvr','qwen']:
        if name!='old':run(name,load_new(name)[0],out)
    for k,row in out.items():save(Path(sys.argv[1])/('jf_'+k+'.csv'),row)
    print('Tilt checks OK')
