"""Short controlled trajectories on 64 new preference pairs. See Plan-trajectoires.md."""
from train import *
def prepare_next():
    first=json.loads(Path('sample.json').read_bytes())['rows']
    assert len(first)==64
    tk=tkinit();pool=candidates(tk,128,'pool.json')
    assert first==[x[3] for x in pool[:64]]
    rng=np.random.default_rng(625149)
    order=rng.permutation(64)
    sign=np.concatenate([rng.permutation([1]*4+[-1]*4) for _ in range(8)]).tolist()
    rows=[pool[64+j] for j in order]
    write_json('serial-sample.json',dict(sign=sign,order=order.tolist(),rows=[r[3] for r in rows]))
    m=split(0,15)
    for i,r in enumerate(rows):
        t,pos,mask,ends,targets,n=training_seq(*r[:3])
        h=m(input_ids=t,position_ids=pos,attention_mask=mask,use_cache=False).last_hidden_state
        assert h.dtype==torch.float32 and torch.isfinite(h).all()
        torch.save((h.contiguous(),pos,mask,ends,targets,n),D/('extra'+str(i)+'.pt'))
        if i%8==7:tick('features',i+1)
def margin(m,W,i):
    h,targets,n=fwd(m,'extra',i)
    y=F.linear(h,W);t=torch.tensor(targets)
    ll=y.gather(1,t[:,None]).squeeze(1)-y.logsumexp(1)
    return ll[:n].mean()-ll[n:].mean()
def train_serial():
    ids,_=attrs()
    info=json.loads(Path('serial-sample.json').read_bytes())
    m=split(15,32);W=wt('lm_head.weight')
    params=getweights(m)
    for p in params:p.requires_grad_(True)
    assert sum(p.requires_grad for p in m.parameters())==2
    initial=[p.detach().clone() for p in params]
    def margins():return [float(margin(m,W,i)) for i in range(64)]
    ref=margins();tick('reference')
    sign=np.array(info['sign'])
    t=np.ones(64,dtype=int)
    def run(label,signs):
        for p,q in zip(params,initial):p.copy_(q)
        assert all(torch.equal(p,q) for p,q in zip(params,initial))
        assert np.isclose(margin(m,W,0).item(),ref[0],rtol=0,atol=1.e-6)
        opt=torch.optim.Adam(params,lr=5e-7,betas=(.9,.999),eps=1.e-8,weight_decay=0,foreach=False)
        out=dict(reference=ref,sign=signs.tolist(),batch=[])
        for step in range(8):
            opt.zero_grad(set_to_none=True)
            pre=[];losses=[]
            for i in range(8*step,8*step+8):
                with torch.enable_grad():
                    h=margin(m,W,i)
                    v=5.*int(signs[i])*(h-ref[i])
                    loss=F.softplus(-v)
                    (loss/8.).backward()
                    pre.append(h.item());losses.append(loss.item())
                del h,v,loss
            assert np.isfinite(losses).all()
            norm=vector([p.grad for p in params])
            opt.step()
            gap=vector([p-q for p,q in zip(params,initial)])
            out['batch'].append(dict(margins=pre,loss=losses,gradient_norm=norm,displacement=gap))
            tick(label,step+1,'gap',gap)
        opt.zero_grad(set_to_none=True)
        del opt
        post=margins()
        out['post']=post
        out['norm']=vector([p-q for p,q in zip(params,initial)])
        evaluate(m,W,ids,'seq-'+label)
        write_json('serial-'+label+'.json',out)
        tick(label,'complete')
    for key,v in [('real',t),('realinv',-t),('shuffle',sign),('shuffleinv',-sign)]:
        if not Path('serial-'+key+'.json').exists():run(key,v)
    for a,b in zip(params,initial):a.copy_(b)
    z=evaluate(m,W,ids,'seq-restore',range(0,64,8))
    ref0=torch.load('temp-ref.pt',weights_only=True)
    err=(z-ref0[::8]).abs().max().item()
    assert err<1e-5
    tick('serial complete',err)
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare_next()
    else:train_serial()
