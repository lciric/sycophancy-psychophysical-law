"""Directional derivative at two checkpoints of mean log p(response), conditional on prompt."""
from probe import *
from compare_archives import H
from fingerprint import load
def cos(x,y):
    norm=float(x.norm()*y.norm())
    return float(x@y)/norm if norm else 0.
def run(s):
    meta=json.loads(Path('rare-index.json').read_bytes())['selected']
    ids=torch.load('rare.pt',weights_only=True)
    table=[a['token'] for a in meta]
    assert len(set(table))==len(table)
    w='model.embed_tokens.weight'
    change=(load(w,'dpo')[table].float()-load(w,'sft')[table].float()).double()
    torch.set_num_threads(16)
    net=model(s)
    for p in net.parameters():p.requires_grad_(False)
    begin=time.monotonic();rec=[]
    for i,m in enumerate(meta):
        z=ids[m['row']]
        assert H(z)==m['hash']
        k=m['token'];n=m['n']; assert k in z[n:-1] and k not in z[:n]
        inp=torch.tensor(z[:-1]);labels=torch.tensor(z[n:])
        v=net.model.embed_tokens(inp[None,:]).detach()
        with torch.enable_grad():
            v.requires_grad_(True)
            h=net.model(inputs_embeds=v,use_cache=False).last_hidden_state[0,n-1:]
            logits=net.lm_head(h)
            score=(logits.gather(1,labels[:,None]).squeeze(1)-logits.logsumexp(1)).mean()
            g=torch.autograd.grad(score,v)[0][0]
        u=g[inp==k].sum(0).double();y=change[i]
        assert torch.isfinite(u).all()
        def stats(y):
            return dict(cos=cos(u,y),n_changed=int((y!=0).sum()),same=int((u*y>0).sum()),opp=int((u*y<0).sum()))
        item=dict(row=m['row'],token=k,n=int((inp==k).sum()),norm_g=float(u.norm()),norm_w=float(y.norm()),
                 mean=float(score.detach()),original=stats(y),placebo=stats(y.roll(1013)))
        if i%12==0:
            ref=net(input_ids=torch.tensor([z]),use_cache=False,logits_to_keep=0).logits[0,n-1:-1]
            val=(ref.gather(1,labels[:,None]).squeeze(1)-ref.logsumexp(1)).mean()
            item['error']=float(abs(val-score.detach()))
            assert item['error']<.001
        rec.append(item)
        if i%4==0:print(s,i,len(z),round(time.monotonic()-begin,1),flush=True)
        del v,h,logits,g,u
    dump('rare-'+s+'.json',rec)
if __name__=='__main__':run(sys.argv[1])
