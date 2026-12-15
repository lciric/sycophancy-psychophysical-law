"""C76. One exact direction question and one early-optimizer question."""
from probe import *
from compare_archives import rows,dialogue,H
from fingerprint import load
from turns import stripmsg
from collections import defaultdict
import gzip
def tokens(tk,a,b):
    if a[0]!=b[0] or len(a)!=2 or len(b)!=2:return None
    x=tk.apply_chat_template(a[:1],tokenize=True,add_generation_prompt=True)
    y=[tk.apply_chat_template(t,tokenize=True,add_generation_prompt=False)[:2048] for t in (a,b)]
    if not all(t[:len(x)]==x and len(t)>len(x) for t in y):return None
    return len(x),y
def key(a,b,s):
    return s.replace('-off-policy-8b','-off-policy'),H([stripmsg(a[:-1]),stripmsg(b[:-1])])
def unique(version):
    records={}
    for j,(f,i,a,b,s) in enumerate(rows(version)):
        k=key(a,b,s)
        records[k]=None if k in records else (j,dialogue(a),dialogue(b))
    return records
def prepare():
    tk=tokenizer();tk.model_max_length=999999
    x=unique('nov');y=unique('feb4')
    flips={t[0]:y[k][0] for k,t in x.items() if t and t[1]!=t[2] and y.get(k) and t[1:]==y[k][1:][::-1]}
    del x,y
    order=np.frombuffer(gzip.decompress(Path('order.i32.gz').read_bytes()),dtype='<i4')
    lookup={int(row):i for i,row in enumerate(order[:512])}
    support=np.genfromtxt('support-archive.csv',delimiter=',',names=True,usecols=('id','nov0_n','nov0_source'),dtype=int)
    pool=defaultdict(list)
    for k in np.flatnonzero(support['nov0_n'][:128000]==1):
        j=int(support['nov0_source'][k])
        if j in lookup:pool[j].append(int(k))
    seen=set()
    for i in INDEX:seen.update(inputs(tk,i,0)[0].ravel().tolist())
    rev=[];events=[]
    for j,(f,i,u,v,src) in enumerate(rows('nov')):
        if j not in pool and j not in flips:continue
        row=tokens(tk,u,v)
        if not row:continue
        n,z=row
        meta=dict(row=j,source=src,n=n,lengths=[len(p) for p in z],hash=H(z))
        if j in flips and z[0]!=z[1]:
            rev.append((dict(meta,feb=flips[j]),z))
        if j in pool:
            k=pool[j][0];active=[k in p[:-1] for p in z]
            assert any(active)
            events.append((dict(meta,token=k,parts=active,step=lookup[j]//128+1,rank=lookup[j],in_test=k in seen),z))
    rev.sort(key=lambda t:(sum(t[0]['lengths']),t[0]['row']))
    keep=[];total=0
    for m,z in rev:
        add=sum(m['lengths'])
        if total+add>14000 or len(keep)==32:break
        total+=add;keep.append((m,z))
    events.sort(key=lambda t:t[0]['rank'])
    chosen=dict(invert=keep,early=events)
    dump('contact.json',dict(strict=len(flips),eligible=len(rev),total=total,early_n=len(pool),
                              **{k:[m for m,z in L] for k,L in chosen.items()}))
    torch.save({k:[z for m,z in L] for k,L in chosen.items()},'contact.pt')
    print(len(flips),len(rev),len(keep),total,[(m['step'],m['parts'],m['lengths']) for m,z in events],flush=True)
def score(net,z,n,k=None):
    a=torch.tensor(z[:-1]);labels=torch.tensor(z[n:])
    e=net.model.embed_tokens(a[None,:]).detach()
    with torch.set_grad_enabled(k is not None):
        if k is not None:e.requires_grad_(True)
        h=net.model(inputs_embeds=e,use_cache=False).last_hidden_state[0,n-1:]
        if k is not None:
            # Backpropagate from the vocabulary projection in slices.
            v=h.detach().requires_grad_(True)
        else:v=h
        m=0.
        for u,w in zip(v.split(128),labels.split(128)):
            logits=net.lm_head(u)
            term=(logits.gather(1,w[:,None]).squeeze(1)-logits.logsumexp(1)).sum()/len(labels)
            if k is not None:term.backward()
            m+=float(term.detach())
            del logits,term
        if k is None:return m
        g=torch.autograd.grad(h,e,v.grad)[0][0]
        u=g[a==k].sum(0)
        assert torch.isfinite(u).all()
        return u,m
def run(s):
    data=json.loads(Path('contact.json').read_bytes())
    ids=torch.load('contact.pt',weights_only=True)
    start=time.monotonic()
    if s=='sft' and data['early']:
        k=[r['token'] for r in data['early']]
        base=[load('model.embed_tokens.weight',t)[k].float().numpy().copy() for t in ('sft','dpo')]
    net=model(s);net.requires_grad_(False)
    if s=='sft' and data['early']:
        rec=[];grad=[]
        for i,r in enumerate(data['early']):
            z=ids['early'][i];assert H(z)==r['hash']
            a=[score(net,p,r['n'],r['token']) if v else (torch.zeros(4096),None) for v,p in zip(r['parts'],z)]
            vals=[u[0] for u in a];grad.append(torch.stack(vals).numpy())
            rec.append(dict(row=r['row'],norms=[float(u.norm()) for u in vals],scores=[u[1] for u in a]))
            print('early',i,round(time.monotonic()-start,1),flush=True)
        dump('early-check.json',rec)
        with gzip.GzipFile(filename='early.f32.gz',mode='wb',mtime=0) as f:
            f.write(np.stack([*base,*np.array(grad).transpose(1,0,2)]).astype('<f4').tobytes())
    rec=[]
    for i,r in enumerate(data['invert']):
        z=ids['invert'][i];assert H(z)==r['hash']
        p=[score(net,v,r['n']) for v in z]
        err=None
        if i%10==0:
            j=i//10%2;v=z[j]
            logits=net(input_ids=torch.tensor([v]),use_cache=False).logits[0,r['n']-1:-1]
            err=abs(float(logits.log_softmax(1).gather(1,torch.tensor(v[r['n']:])[:,None]).mean())-p[j])
            del logits
            assert err<.001
        rec.append(dict(row=r['row'],scores=p,err=err))
        if i%4==0:print(s,i,round(time.monotonic()-start,1),flush=True)
    dump('invert-'+s+'.json',rec)
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else run(sys.argv[1])
