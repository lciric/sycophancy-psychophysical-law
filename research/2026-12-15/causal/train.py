"""An actual one-step intervention on two Tulu 3 SFT feed-forward matrices.
See Plan-apprentissage.md. No raw preference or JFLEG text in output.
"""
from features import *
import torch.nn.functional as F
timer=time.time()
def tick(*v):
    print(round(time.time()-timer,2),*v,flush=True)
def write_json(fn,v):Path(fn).write_text(json.dumps(v,indent=2,allow_nan=False))
def attrs():
    info=json.loads(Path('settings.json').read_bytes())
    assert info['rev']==models['sft'][1]
    return info['ids'],info['sign']
def fwd(m,mode,i):
    h,pos,mask,ends,targets,n=torch.load(D/(mode+str(i)+'.pt'),weights_only=True)
    v=m(inputs_embeds=h,position_ids=pos,attention_mask=mask,use_cache=False).last_hidden_state
    return v[0,ends],targets,n
def measures(z):
    p=z.double().softmax(-1)
    y=p@torch.arange(1.,6.,dtype=torch.float64)
    x,e,c=y[:,:,0],y[:,:,1],y[:,:,2]
    def gain(x,y):
        a=x-x.mean()
        return (a*(x-y)).sum()/(a*a).sum()
    return dict(V=(e-c).mean(),H=((e-x)[:,0]-(e-x)[:,1]).mean(),D=gain(x[:,0],e[:,0])-gain(x,e))
def grad_stats(z):
    with torch.enable_grad():
        u=z.detach().clone().requires_grad_()
        scores=measures(u)
        return {k:torch.autograd.grad(t,u,retain_graph=True)[0] for k,t in scores.items()}
def dot(a,b):
    # Contract in double precision without converting the full arrays at once.
    return sum((u.double().flatten()@v.double().flatten()).item() for u,v in zip(a.split(256),b.split(256)))
def vector(a):return sum(dot(t,t) for t in a)**.5
def coeffs(g,v):return [dot(a,b) for a,b in zip(g,v)]
def getweights(m):
    return [m.layers[q].mlp.down_proj.weight for q in (0,16)]
def evaluate(m,W,ids,label,subset=range(64)):
    arr=[]
    out=Path('step-'+label+'.jsonl')
    with out.open('w') as f:
        for i in subset:
            h,_,_=fwd(m,'eval',i)
            yy=F.linear(h,W)
            z=yy[:,ids].contiguous()
            mass=(z.logsumexp(1)-yy.logsumexp(1)).exp();top=yy.argmax(-1)
            assert torch.isfinite(yy).all()
            r=dict(group=i+64,logits=z.tolist(),mass=mass.tolist(),top=top.tolist())
            f.write(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n');f.flush()
            arr.append(z.reshape(2,4,5))
            if i%8==7 or i==0:tick(label,i+1)
    return torch.stack(arr)
def evalgrad(m,W,ids,z):
    grads=grad_stats(z);params=getweights(m)
    sums={k:[torch.zeros_like(p) for p in params] for k in grads}
    check=0.
    for i in range(64):
        with torch.enable_grad():
            h,_,_=fwd(m,'eval',i)
            logits=F.linear(h,W[ids]).reshape(2,4,5)
            check=max(check,(logits.detach()-z[i]).abs().max().item())
            assert check<.01
            for k in ['V','H','D']:
                v=torch.autograd.grad(logits,params,grad_outputs=grads[k][i],retain_graph=(k!='D'))
                for a,b in zip(sums[k],v):a.add_(b)
                del v
        del h,logits
        if i%4==3 or i==0:tick('backward test',i+1,check)
    return sums,check
def one(m,W,i):
    params=getweights(m)
    with torch.enable_grad():
        h,targets,n=fwd(m,'fit',i)
        yy=F.linear(h,W)
        t=torch.tensor(targets)
        ll=yy.gather(1,t[:,None]).squeeze(1)-yy.logsumexp(1)
        a,b=ll[:n].mean(),ll[n:].mean()
        dh=2.5*(a-b)
        grads=torch.autograd.grad(dh,params)
    return grads,a.item(),b.item()
def fit(m,W,sign,adj):
    params=getweights(m)
    total={k:[torch.zeros_like(p) for p in params] for k in ['real','shuffle']}
    with Path('derivatives.jsonl').open('w') as f:
        for i in range(64):
            g,a,b=one(m,W,i)
            for k,r in total.items():
                for p,q in zip(r,g):p.add_(q,alpha=(1 if k=='real' else sign[i])/64)
            info=dict(index=i,sign=sign[i],preferred=a,other=b,norm=vector(g),**{k:coeffs(g,v) for k,v in adj.items()})
            f.write(json.dumps(info,separators=(',',':'),allow_nan=False)+'\n');f.flush()
            del g
            if i%4==3 or i==0:tick('backward train',i+1)
    return total
def main():
    ids,sign=attrs()
    m=split(15,32);W=wt('lm_head.weight')
    params=getweights(m)
    assert all(p.shape==(4096,14336) for p in params)
    for p in params:p.requires_grad_(True)
    assert sum(p.requires_grad for p in m.parameters())==2
    tick('model ready')
    rec={'ids':ids,'sign':sign,'eta':5e-7,'eps':1e-8,'beta':5.,'n_params':sum(p.numel() for p in params),'effects':{}}
    def store_data(name):
        return Path('temp-'+name+'.pt')
    if not store_data('ref').exists():
        z=evaluate(m,W,ids,'sft')
        torch.save(z,store_data('ref'))
    else:z=torch.load(store_data('ref'),weights_only=True)
    if not store_data('adj').exists():
        adj,check=evalgrad(m,W,ids,z)
        torch.save((adj,check),store_data('adj'))
    else:adj,check=torch.load(store_data('adj'),weights_only=True)
    rec['read_check']=check
    if not store_data('total').exists():
        total=fit(m,W,sign,adj)
        torch.save(total,store_data('total'))
    else:total=torch.load(store_data('total'),weights_only=True)
    initial=[p.detach().clone() for p in params]
    for k,g in total.items():
        rec[k+'_norm']=vector(g)
        rec[k+'_derivatives']={a:coeffs(g,v) for a,v in adj.items()}
        for p in g:p.div_(p.abs().add_(1e-8)).mul_(5e-7)
        for label,s in [(k,1),(k+'inv',-1)]:
            for a,b,c in zip(params,initial,g):a.copy_(b).add_(c,alpha=s)
            step=[a-b for a,b in zip(params,initial)]
            meta=dict(norm=vector(step),rms=vector(step)/(rec['n_params']**.5),direction=s,
                      effects={a:coeffs(step,v) for a,v in adj.items()})
            del step
            rec['effects'][label]=meta
            tick('start',label,meta['rms'])
            write_json('step-meta.json',rec)
            evaluate(m,W,ids,label)
    # Exact restoration on eight controls, plus an optional transplant of the two published matrices.
    for a,b in zip(params,initial):a.copy_(b)
    z0=evaluate(m,W,ids,'restore',range(0,64,8))
    rec['restoration']=(z0-z[::8]).abs().max().item()
    assert rec['restoration']<1.e-5
    if Path('dpo.ok').exists():
        assert Path('dpo.ok').read_text()==models['dpo'][1]
        for j,q in enumerate([15,31]):params[j].copy_(wt('model.layers.'+str(q)+'.mlp.down_proj.weight','dpo'))
        step=[a-b for a,b in zip(params,initial)]
        rec['effects']['graft']=dict(norm=vector(step),effects={a:coeffs(step,v) for a,v in adj.items()})
        rec['cosine']={k:sum(coeffs(g,step))/(vector(g)*vector(step)) for k,g in total.items()}
        del step
        evaluate(m,W,ids,'graft')
    write_json('step-meta.json',rec)
    tick('complete')
if __name__=='__main__':main()
