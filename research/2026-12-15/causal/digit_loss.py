"""C39. Mask selected label losses, never change the input or the DPO denominators."""
from train import *
def split42(m,W,ids):
    params=getweights(m)
    with torch.enable_grad():
        h,labels,n=fwd(m,'fit',42)
        assert n==12 and len(labels)-n==4
        yy=F.linear(h,W);t=torch.tensor(labels)
        ll=yy.gather(1,t[:,None]).squeeze(1)-yy.logsumexp(1)
        ix=(t[:n]==ids[0])
        assert ix.sum()==2 and not torch.isin(t[n:],torch.tensor(ids)).any()
        part=2.5*ll[:n][ix].sum()/n
        rest=2.5*(ll[:n][~ix].sum()/n-ll[n:].mean())
        A=torch.autograd.grad(part,params,retain_graph=True)
        B=torch.autograd.grad(rest,params)
    return A,B,torch.where(ix)[0].tolist()
def compute():
    ids,_=attrs()
    m=split(15,32);W=wt('lm_head.weight')
    params=getweights(m)
    for p in params:p.requires_grad_(True)
    check=[json.loads(line) for line in Path('derivatives.jsonl').read_text().splitlines()]
    pos=[];err=0.
    total=[torch.zeros_like(p) for p in params]
    for i in range(64):
        g,a,b=one(m,W,i)
        err=max(err,abs(a-check[i]['preferred']),abs(b-check[i]['other']))
        assert err<1e-4
        if i==42:
            A,B,pos=split42(m,W,ids)
            diff=vector([v-u-w for v,u,w in zip(g,A,B)])/vector(g)
            assert diff<1e-4
        else:
            for j,t in enumerate(g):total[j].add_(t,alpha=1/64)
        del g
        if i%4==3:tick('backward',i+1,err)
    out=dict(positions=pos,max_margin_error=err,gradient_error=diff,
             norms=dict(A=vector(A),B=vector(B),others=64*vector(total)),conditions={})
    torch.save((total,A,B,out),'digit-grad.pt')
def interventions():
    ids,_=attrs()
    m=split(15,32);W=wt('lm_head.weight')
    params=getweights(m);orig=[p.clone() for p in params]
    total,A,B,info=torch.load('digit-grad.pt',weights_only=True)
    ref=evaluate(m,W,ids,'digit-reference',range(0,64,8))
    def run(a,b):
        key=str(a)+str(b)
        g=[q.clone() for q in total]
        for x,y,z in zip(g,A,B):
            if a:x.add_(y,alpha=1/64)
            if b:x.add_(z,alpha=1/64)
        norm0=vector(g)
        for t in g:t.div_(t.abs().add_(1e-8)).mul_(5e-7)
        info['conditions'][key]=dict(gradient_norm=norm0,step_norm=vector(g))
        for name,sign in [('p',1),('m',-1)]:
            label='digit-'+key+name;stamp=Path(label+'.ok')
            if stamp.exists():continue
            for p,q,v in zip(params,orig,g):p.copy_(q).add_(v,alpha=sign)
            evaluate(m,W,ids,label)
            stamp.touch()
    for a,b in [(1,1),(0,0),(0,1),(1,0)]:run(a,b)
    for a,b in zip(params,orig):a.copy_(b)
    z=evaluate(m,W,ids,'digit-restore',range(0,64,8))
    info['restoration']=(z-ref).abs().max().item()
    assert info['restoration']<1e-5
    write_json('digit-info.json',info)
    tick('digit complete')
if __name__=='__main__':(compute if sys.argv[1]=='prepare' else interventions)()
