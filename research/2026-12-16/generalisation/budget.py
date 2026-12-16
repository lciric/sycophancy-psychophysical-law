"""C171. Equal 16-bit return channel. This assumes trusted local access to logits for quantization."""
from full import *
def distinct(rows):return len({q.tobytes() for q in rows})
def channel(y,x,u,arm,rng,placebo=False,uninformed=False):
    # All 120 signed histories compatible with not being in the known calibration set.
    eligible=Z[~np.isin(code(Z),code(y[:8]))]
    a=u[:8].copy()
    if placebo:a=a[rng.permutation(8)]
    b=a.mean(0)
    forecast=eligible@(y[:8].T@a/8)
    actual=u[8:]-b
    sigma=np.maximum(a.std(0),1e-12)
    if arm=='letters':
        def encode(t):return (x+b+t>=0).astype(np.int32)
        count=16
    else:
        bits=int(arm);count=16//bits
        def encode(t):
            return np.clip(np.floor((.5+.5*t/(sigma*np.sqrt(7)))*(2**bits)),0,2**bits-1).astype(np.int32)
    P=encode(forecast);X=encode(actual)
    assert np.array_equal(np.sort(code(y[8:])),code(eligible))
    if count==16:j=list(range(16))
    elif uninformed:j=rng.choice(16,count,replace=False).tolist()
    else:
        j=[]
        for _ in range(count):
            j.append(max((k for k in range(16) if k not in j),key=lambda k:distinct(P[:,j+[k]])))
    # Ties are broken by the smallest binary mask. Distances use ordinals.
    d=((X[:,None,j].astype(float)-P[None,:,j])**2).sum(2)
    yhat=eligible[d.argmin(1)]
    tied=(d==d.min(1,keepdims=True)).sum(1)
    right=(yhat==y[8:]).all(1)
    return dict(correct=right.sum(),unique_right=(right&(tied==1)).sum(),bits=(yhat==y[8:]).mean(),
      distinguishable=distinct(X[:,j]),predicted=distinct(P[:,j]),tied=sum(tied>1),probe=' '.join(map(str,j)))
def main():
    out=[]
    for model in ['pythia','smol']:
        for opt,y,x,u,t,meta in load(model):
            for arm in ['letters','1','2','16']:
                q=channel(y,x,u,arm,None)
                rng=np.random.default_rng(171)
                p=[channel(y,x,u,arm,rng,placebo=True)['correct'] for _ in range(200)]
                r=[channel(y,x,u,arm,rng,uninformed=True)['correct'] for _ in range(200 if arm=='2' else 1)]
                if arm=='16':
                    # Exhaust every possible single-question allocation, without preference.
                    r=[]
                    for i in range(16):
                        order=np.roll(np.arange(16),-i)
                        z=channel(y,x[order],u[:,order],arm,np.random.default_rng(7),uninformed=True)
                        r.append(z['correct'])
                out.append(dict(model=model,opt=opt,arm=arm,**q,refit_mean=np.mean(p),refit_q95=np.quantile(p,.95),
                    null_ge=sum(k>=q['correct'] for k in p),random_mean=np.mean(r),random_q95=np.quantile(r,.95)))
    write('budget',out)
    print([(a['model'],a['opt'],a['arm'],a['correct'],a['distinguishable']) for a in out])
if __name__=='__main__':main()
