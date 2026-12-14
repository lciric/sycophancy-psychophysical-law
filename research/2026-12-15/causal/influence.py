"""C19 controlled local influence of the labels after Adam scaling."""
from train import *
I=Path('gradients')
def load(name):return torch.load('temp-'+name+'.pt',weights_only=True)
def cache():
    I.mkdir(exist_ok=True)
    m=split(15,32);W=wt('lm_head.weight')
    for p in getweights(m):p.requires_grad_(True)
    obs=[json.loads(line) for line in Path('derivatives.jsonl').read_text().splitlines()]
    for i in range(64):
        file=I/(str(i)+'.pt')
        if not file.exists():
            g,a,b=one(m,W,i)
            assert abs(a-obs[i]['preferred'])+abs(b-obs[i]['other'])<1e-5
            torch.save(tuple(t.contiguous() for t in g),I/'tmp.pt')
            (I/'tmp.pt').replace(file)
            del g
        if i%4==3:tick('gradient',i+1)
def signs():
    rng=np.random.default_rng(625151)
    r=np.array([rng.permutation([1]*32+[-1]*32) for i in range(512)])
    v=np.vstack((np.ones(64),np.array(attrs()[1]),r,1-np.eye(64),1-2*np.eye(64)))
    names=['real','shuffle']+['random']*512+['omit']*64+['flip']*64
    return torch.tensor((v/np.abs(v).sum(1,keepdims=True)),dtype=torch.float32),names
def project():
    table=[json.loads(t) for t in Path('derivatives.jsonl').read_text().splitlines()]
    large=int(np.argmax([abs(sum(x['V'])) for x in table]));assert large==42
    g=[torch.load(I/(str(i)+'.pt'),weights_only=True,mmap=True) for i in range(64)]
    adj,_=load('adj')
    signs0,names=signs();n=len(names)
    proj=torch.zeros((2,n,3),dtype=torch.float64)
    picked=[torch.empty_like(v) for v in g[0]]
    block=131072
    for layer in (0,1):
        m=g[0][layer].numel()
        assert m%block==0
        src=[x[layer].view(-1) for x in g]
        grad=[adj[k][layer].view(-1) for k in ('V','H','D')]
        for a in range(0,m,block):
            h=slice(a,a+block)
            t=torch.stack([r[h] for r in src])
            step=signs0@t
            step.div_(step.abs().add_(1e-8)).mul_(5e-7)
            picked[layer].view(-1)[h].copy_(step[514+large])
            proj[layer]+=(step@torch.stack([r[h] for r in grad]).T).double()
            del step,t
            if (a//block)%64==0:tick('project',layer,a//block)
    assert torch.isfinite(proj).all()
    rows=[]
    for i,label in enumerate(names):
        rows.append(dict(label=label,index=i if i<2 else i-2 if i<514 else (i-514)%64,
                **{k:proj[:,i,d].tolist() for d,k in enumerate(('V','H','D'))}))
    meta=json.loads(Path('step-meta.json').read_text())
    for i in [0,1]:
        for k in ('V','H','D'):
            err=max(abs(x-y) for x,y in zip(rows[i][k],meta['effects'][names[i]]['effects'][k]))
            tick('projection',i,k,err)
            assert err<1e-6
    torch.save(picked,'omit.pt')
    with Path('projections.jsonl').open('w') as stream:
        for r in rows:stream.write(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n')
def actual():
    m=split(15,32);W=wt('lm_head.weight');ids=attrs()[0]
    params=getweights(m);orig=[x.clone() for x in params]
    picked=torch.load('omit.pt',weights_only=True)
    receipt=dict(norm=vector(picked),pair=42)
    for k,s in [('omit',1),('omitinv',-1)]:
        for a,b,c in zip(params,orig,picked):a.copy_(b).add_(c,alpha=s)
        evaluate(m,W,ids,k)
    for a,b in zip(params,orig):a.copy_(b)
    z=evaluate(m,W,ids,'omitrestore',range(0,64,8))
    receipt['restoration']=(z-load('ref')[::8]).abs().max().item()
    assert receipt['restoration']<1e-5
    write_json('omit.json',receipt)
    tick('finished')
if __name__=='__main__':dict(cache=cache,project=project,actual=actual)[sys.argv[1]]()
