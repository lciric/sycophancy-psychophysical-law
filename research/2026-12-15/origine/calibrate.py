"""C75. Rerun local derivatives and record rounded endpoints, without text."""
from probe import *
from compare_archives import rows,H
from fingerprint import load
from collections import defaultdict
import gzip
def select():
    tk=tokenizer();tk.model_max_length=999999
    omit={u['row'] for u in json.loads(Path('rare-index.json').read_bytes())['selected']}
    order=np.frombuffer(gzip.decompress(Path('order.i32.gz').read_bytes()),dtype='<i4')
    assert len(order)==269302 and hashlib.sha256(order.tobytes()).hexdigest()=='09d63adf3a9791b1a5ba822a82efca5e0a42c4ce852dfd61e44aa5003fdfd530'
    lookup={int(i):j for j,i in enumerate(order)}
    a=np.genfromtxt('support-archive.csv',delimiter=',',names=True,usecols=('id','nov0_n','nov0_source'),dtype=int)
    pool=defaultdict(list)
    for k in np.flatnonzero(a['nov0_n'][:128000]==1):
        pool[int(a['nov0_source'][k])].append(int(k))
    target=set(pool)-omit
    items={};skip=0
    for j,(f,i,u,v,src) in enumerate(rows('nov')):
        if j not in target or u[0]!=v[0]:continue
        y=[tk.apply_chat_template(t,tokenize=True,add_generation_prompt=False) for t in (u,v)]
        x=tk.apply_chat_template(u[:1],tokenize=True,add_generation_prompt=True)
        if max(map(len,y))>512 or sum(map(len,y))>768:continue
        if any(t[:len(x)]!=x or t[-1]!=tk.eos_token_id or len(t)<=len(x) for t in y):continue
        for k in pool[j]:
            if (k in y[0][:-1])==(k in y[1][:-1]):continue
            side=int(k in y[1][:-1]);z=y[side]
            assert k not in x
            items[j]=(dict(row=j,rank=lookup[j],step=lookup[j]//128+1,source=src,token=k,side=side,n=len(x),
                        length=len(z),hash=H(z),lengths=[len(p) for p in y]),z)
            break
    print('eligible',len(items),len(target));ids=sorted(items,key=lookup.get)[:16];assert len(ids)==16
    test=set()
    for i in INDEX:
        t=inputs(tk,i,0)[0];test.update(t.ravel().tolist())
    subset=[items[j] for j in ids]
    for r,z in subset:r['in_test']=r['token'] in test
    dump('calib.json',[r for r,z in subset])
    torch.save([z for r,z in subset],'calib.pt')
    print([(r['step'],r['length'],r['side']) for r,z in subset])
def collect():
    meta=json.loads(Path('calib.json').read_bytes())
    ids=torch.load('calib.pt',weights_only=True)
    table=[r['token'] for r in meta];tk=tokenizer()
    assert len(set(table))==len(table)==16
    entry='model.embed_tokens.weight'
    bases=[load(entry,s)[table].float().numpy().copy() for s in ('sft','dpo')]
    net=model('sft');net.requires_grad_(False)
    gradients=np.zeros((2,16,4096),dtype='<f4')
    checks=[];start=time.monotonic()
    for i,(r,z) in enumerate(zip(meta,ids)):
        assert H(z)==r['hash'] and r['length']==len(z)
        for bos in (0,1):
            t=[tk.bos_token_id]*bos+z;n=r['n']+bos;k=r['token']
            inp=torch.tensor(t[:-1]);labels=torch.tensor(t[n:])
            u=net.model.embed_tokens(inp[None,:]).detach()
            with torch.enable_grad():
                u.requires_grad_(True)
                h=net.model(inputs_embeds=u,use_cache=False).last_hidden_state[0,n-1:]
                logits=net.lm_head(h)
                m=(logits.gather(1,labels[:,None]).squeeze(1)-logits.logsumexp(1)).mean()
                g=torch.autograd.grad(m,u)[0][0]
            x=g[inp==k].sum(0)
            assert x.isfinite().all() and float(x.norm())>0
            gradients[bos,i]=x.numpy()
            err=None
            if i%5==0:
                a=net(input_ids=torch.tensor([t]),use_cache=False).logits[0,n-1:-1]
                err=abs(float((a.gather(1,labels[:,None]).squeeze(1)-a.logsumexp(1)).mean()-m.detach()))
                assert err<.001
            checks.append(dict(index=i,bos=bos,norm=float(x.norm()),mean=float(m.detach()),err=err))
            del g,h,logits,u,m
        print(i,r['step'],len(z),round(time.monotonic()-start,1),flush=True)
    dump('calib-check.json',checks)
    with gzip.GzipFile(filename='calib.f32.gz',mode='wb',mtime=0) as f:
        f.write(np.stack([*bases,*gradients]).astype('<f4').tobytes())
if __name__=='__main__':select() if sys.argv[1]=='prepare' else collect()
