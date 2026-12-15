"""Short matched dense DPO trajectories on CPU. One new process per arm.
Gradients are applied after accumulation for a single unique, untied parameter.
Store FP32 Adam states on local scratch rather than holding four model copies.
"""
from matched import *
from pathlib import Path
import math,resource,sys,gzip
from collections import Counter
import torch.nn.functional as F
import gc
LR=[5e-7,1.e-6/3.,5.e-7/3.]
ARMS={'nov':(0,1),'inverse':(0,-1),'noise':(0,2),'opposite':(0,-2),'feb':(1,1),'febinv':(1,-1)}
def choose():
    rows0=json.loads(Path('matched.json').read_bytes())['records']
    seq=np.frombuffer(gzip.decompress(Path('order.i32.gz').read_bytes()),dtype='<i4')
    assert len(seq)==269302 and len(set(seq))==len(seq)
    rank={i:k for k,i in enumerate(seq.tolist())}
    parts=list(json.loads(Path('archives.json').read_bytes())['nov']['files'])
    import pyarrow.parquet as pq
    sizes=[pq.ParquetFile('nov/'+p).metadata.num_rows for p in parts]
    selected=[]
    for src in sorted({r['source'] for r in rows0}):
        rr=[r for r in rows0 if r['source']==src]
        def cost(r):
            lens=r['lengths'];return 2*r['prefix']+max(sum(lens[:2]),sum(lens[2:])),r['index']
        for r in sorted(rr,key=cost)[:3]:
            f,i=r['nov'];pos=sum(sizes[:f])+i
            selected.append(dict(index=r['index'],source=src,position=pos,rank=rank[pos],lot=rank[pos]//128+1))
    selected.sort(key=lambda t:t['rank'])
    assert len(selected)==12
    return selected
def prepare(arm):
    qq=choose()
    data=torch.load('matched.pt',weights_only=True)
    ref=json.loads(Path('paired-sft.json').read_bytes())
    seeds=np.random.default_rng(625170)
    scrambled=np.concatenate([seeds.permutation([1,1,-1,-1]) for _ in range(3)])
    version,variant=ARMS[arm];i=2*version
    signed=np.sign(variant)*(scrambled if abs(variant)==2 else np.ones(12,dtype=int))
    group=[];h=[]
    for a in qq:
        j=a['index'];n,y=data[j]
        assert ref[j]['index']==j
        group.append((n,y[i:i+2]))
        h.append(ref[j]['mean'][i]-ref[j]['mean'][i+1])
    return qq,group,torch.tensor(h,dtype=torch.float32),torch.tensor(signed,dtype=torch.float32)
class Moments:
    def __init__(self,model,root):
        self.root=Path(root);self.root.mkdir(exist_ok=True)
        self.map={p:i for i,p in enumerate(model.parameters()) if p.requires_grad}
        assert len(self.map)>0
        self.handles=[p.register_post_accumulate_grad_hook(self.push) for p in self.map]
    def begin(self,j):
        self.j=j;self.seen=set()
        self.gg=0.;self.ss=0.;self.pp=0;self.size=0
    @torch.no_grad()
    def push(self,p):
        i=self.map[p]
        assert i not in self.seen
        self.seen.add(i);j=self.j;t=j+1
        g=p.grad.detach().reshape(-1);u=p.detach().view(-1)
        assert p.dtype==g.dtype==torch.float32 and len(g)==len(u)
        self.size+=len(g)
        old=self.root/('mom-'+str(i)+'.dat')
        wr=self.root/('next-'+str(i)+'.tmp')
        # After the first step keep the unmodified gradient, a sufficient
        # statistic for both moments. After the second, store m and v.
        if j:fr=old.open('rb')
        if j<2:fw=wr.open('wb')
        for q,x in zip(g.split(4194304),u.split(4194304)):
            def readvec():
                v=np.fromfile(fr,dtype='<f4',count=len(q))
                assert v.size==len(q)
                return torch.from_numpy(v)
            if j==0:
                q.numpy().tofile(fw)
                m=.1*q;v=.001*q.square()
            elif j==1:
                f=readvec()
                m=(.1*f).mul_(.9).add_(q,alpha=.1)
                v=(.001*f.square()).mul_(.999).addcmul_(q,q,value=.001)
                m.numpy().tofile(fw);v.numpy().tofile(fw)
            else:
                m=readvec().mul_(.9).add_(q,alpha=.1)
                v=readvec().mul_(.999).addcmul_(q,q,value=.001)
            delta=m.div_(1-.9**t).div_(v.sqrt_().div_(math.sqrt(1-.999**t)).add_(1e-8))
            z=x.clone()
            x.add_(delta,alpha=-LR[j])
            z.sub_(x)
            self.ss+=float(z@z);self.gg+=float(q@q)
            self.pp+=int(torch.count_nonzero(z))
        if j:
            assert not fr.read(1);fr.close()
        if j<2:
            fw.close();wr.replace(old)
        else:old.unlink()
        p.grad=None
    def end(self):
        assert self.seen==set(self.map.values())
        assert np.isfinite(self.gg+self.ss) and min(self.gg,self.ss)>0
        return dict(n=self.size,blocks=len(self.seen),touched=self.pp,gradient=self.gg**.5,delta=self.ss**.5)
    def close(self):
        for handle in self.handles:handle.remove()
        self.map.clear()
def test():
    # The hidden small batch uses a shared trunk and independent losses in
    # one graph, as in the dense update. Compare to unmodified PyTorch Adam.
    import copy,tempfile
    torch.manual_seed(93120)
    with torch.enable_grad(), tempfile.TemporaryDirectory() as path:
        m=torch.nn.Sequential(torch.nn.Linear(8,16),torch.nn.SiLU(),torch.nn.Linear(16,3))
        q=copy.deepcopy(m)
        opt=torch.optim.Adam(q.parameters(),lr=LR[0],foreach=False,eps=1.e-8)
        fn=Moments(m,path)
        for t in range(3):
            fn.begin(t);opt.zero_grad(set_to_none=True)
            data=torch.randn((9,8))
            def loss(model):
                h=model(data);return (h**2).mean()+h.sin().mean()
            loss(m).backward();fn.end()
            opt.param_groups[0]['lr']=LR[t];loss(q).backward();opt.step()
            e=max((a-b).detach().abs().max().item() for a,b in zip(m.parameters(),q.parameters()))
            assert e<1.e-7
        fn.close()
        return e
def forward(net,group):
    v=measure(net,group).reshape(-1,2)
    return v[:,0]-v[:,1]
def main(arm):
    start=time.monotonic();tk=tokenizer()
    def tick(*a):print(arm,round(time.monotonic()-start,1),round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1048576,1),*a,flush=True)
    meta=dict(arm=arm,control=test(),lr=LR,steps=[])
    rows0,data,ref,sign=prepare(arm)
    meta.update(rows=rows0,ref=ref.tolist(),sign=sign.tolist())
    net=model()
    net.requires_grad_(True)
    assert sum(p.numel() for p in net.parameters())==8030326784
    assert len({p.data_ptr() for p in net.parameters()})==sum(1 for p in net.parameters())
    assert net.config.attention_dropout==0
    net.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False})
    net.train();net.config.use_cache=False
    fn=Moments(net,'scratch')
    tick('model ready')
    for j in range(3):
        ii=slice(4*j,4*j+4);batch=data[ii]
        fn.begin(j)
        with torch.enable_grad():
            h=forward(net,batch)
            gap=h-ref[ii]
            if j==0:assert float(gap.detach().abs().max())<.001
            loss=F.softplus(-5*sign[ii]*gap).mean()
            item=dict(pre=h.detach().tolist(),loss=loss.item(),tokens=sum(len(q) for _,v in batch for q in v))
            tick('forward',j,item['tokens'],loss.item())
            loss.backward()
        item.update(fn.end())
        assert item['n']==8030326784
        meta['steps'].append(item)
        tick('applied',j,item['delta']);del gap,h,loss
    fn.close();del fn;gc.collect()
    net.gradient_checkpointing_disable();net.eval();net.config.use_cache=True
    assert all(p.grad is None for p in net.parameters())
    observed=torch.cat([forward(net,data[i:i+4]) for i in range(0,12,4)])
    meta['final']=observed.tolist();tag='dense-'+arm
    dump(tag+'-meta.json',meta)
    torch.save(states(net,tk,0),tag+'.pt')
    tick('training complete')
    dump(tag+'.json',observe(net,tk,tag,0))
    tick('complete')
def readout(names):
    net=model();tk=tokenizer()
    for name in names:
        if Path('route-'+name+'.json').exists():continue
        u=torch.load('dense-'+name+'.pt',weights_only=True)
        dump('route-'+name+'.json',observe(net,tk,'sft0',0,{'route-'+name:u}))
if __name__=='__main__':
    if sys.argv[1]=='control':print('Adam discrepancy',test())
    elif sys.argv[1]=='readout':readout(sys.argv[2].split(','))
    else:main(sys.argv[1])
