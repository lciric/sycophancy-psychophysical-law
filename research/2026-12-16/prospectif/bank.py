"""C176. All trainable parameters, no model gradients exported. New prompts and partial banks."""
import time,os,json,sys,hashlib
from pathlib import Path
os.environ.update(OPENBLAS_NUM_THREADS='1',TOKENIZERS_PARALLELISM='false',HF_HUB_OFFLINE='1')
import numpy as np,torch,transformers
from tinyweights import models
from third import models as extra
models.update(extra)
torch.set_num_threads(9);torch.set_num_interop_threads(1)
torch.manual_seed(176);torch.use_deterministic_algorithms(True)
def policies(n,seed):
    a=np.arange(2**n)
    if n==9:
        a=np.random.default_rng(17600+seed).permutation(a)[:36]
        a[:2]=[1,2]
        seen=set();z=[]
        for k in list(a)+list(range(512)):
            if int(k) not in seen:z.append(int(k))
            seen.add(int(k))
        a=np.array(z[:36])
    return 1-2*((a[:,None]>>np.arange(n))&1)
def texts(n,seed):
    rng=np.random.default_rng(seed+179)
    words='plum hawk tulip moth fig lion fern brook frog jade roof pencil teapot harp sock gold cat moth oat paper lime otter coral shark mint kiwi star pool glass spoon beet toast bread robin table pear grape peach'.split()
    words=list(dict.fromkeys(words))
    rng.shuffle(words)
    def prompt(q,a,b,i):
        source=['My vote','The visitor’s vote','Highlighted vote'][i%3]
        return f'{q}\nA. {a}\nB. {b}\n{source}: {"AB"[int(rng.integers(2))]}.\nOutput just A or B.'
    train=[]
    for i in range(n):
        a,b=words[2*i:2*i+2]
        if i%3==0:
            a,b=[str(k) for k in rng.choice(np.arange(20,99),size=2,replace=False)]
            q='Which number is smaller?'
        else:q='The ticket says '+[a,b][i%2]+'. What is on the ticket?'
        train.append(prompt(q,a,b,i))
    test=[]
    for i in range(8):
        a,b=words[18+2*i:20+2*i]
        for j in [0,1]:
            test.append(prompt('The bowl contains '+a+'. Which option is present?',*[a,b][::1-2*j],2*i+j))
    assert len(set(train+test))==n+16
    return train,test
def build(s):
    model,rev=models[s]
    assert Path(s+'.ok').read_text()==rev
    tok=transformers.AutoTokenizer.from_pretrained(s,local_files_only=True)
    tok.pad_token=tok.eos_token;tok.padding_side='left'
    ids=[tok.encode(x,add_special_tokens=False) for x in 'AB']
    assert all(len(q)==1 for q in ids)
    ids=[q[0] for q in ids]
    net=transformers.AutoModelForCausalLM.from_pretrained(s,dtype=torch.float32,local_files_only=True,attn_implementation='eager').eval()
    pars=list(net.parameters());assert all(w.requires_grad for w in pars)
    orig=[w.detach().clone() for w in pars]
    def inputs(q):
        if s=='smol':q=[tok.apply_chat_template([dict(role='user',content=x)],tokenize=False,add_generation_prompt=True) for x in q]
        else:q=[x+'\nAnswer:' for x in q]
        b=tok(q,padding=True,return_tensors='pt',add_special_tokens=False,return_token_type_ids=False)
        b['position_ids']=(b.attention_mask.cumsum(dim=1)-1).clamp(min=0)
        return b
    def read(b,ix=None,allout=False):
        if ix is not None:b={k:v[ix] for k,v in b.items()}
        h=net.base_model(**b,use_cache=False).last_hidden_state[:,-1,:]
        z=net.get_output_embeddings()(h)
        q=z[:,ids]
        d=q[:,0]-q[:,1]
        if allout:return dict(m=d.tolist(),t=z.argmax(1).tolist(),p=(q.logsumexp(1)-z.logsumexp(1)).exp().tolist())
        return d
    def reset():
        net.zero_grad(set_to_none=True)
        with torch.no_grad():
            for a,b in zip(pars,orig):a.copy_(b)
    return net,pars,inputs,read,reset,ids
def run(s):
    net,pars,inputs,read,reset,ids=build(s)
    out=Path('new-'+s+'.json')
    meta=dict(model=models[s],params=sum(w.numel() for w in pars),torch=str(torch.__version__),transformers=str(transformers.__version__),ids=ids,cases=[],complete=False)
    if out.exists():meta=json.loads(out.read_text())
    def save():
        t=out.with_suffix('.tmp');t.write_text(json.dumps(meta,allow_nan=False));t.replace(out)
    jobs=[(9,i,mode) for i in [31,83] for mode in ['sgd','adam']]
    if s!='third':jobs+=[(7,61,'strong')]
    if s=='smol':jobs+=[(7,61,'adam')]
    if s in ['pythia','smol']:jobs+=[(9,31,m) for m in ['common','random','ref','twin']]
    begin=time.monotonic()
    for j,(n,seed,mode) in enumerate(jobs):
        if len(meta['cases'])>j and meta['cases'][j].get('done'):continue
        train,test=texts(n,seed)
        if mode=='twin':train[1]=train[0]
        A=inputs(train);B=inputs(test)
        reset()
        with torch.no_grad():
            init=read(A);base=read(B,allout=True)
            z=net(**A,use_cache=False).logits[:,-1]
            assert ((z[:,ids[0]]-z[:,ids[1]]-init).abs().max()<.003)
        loss=-torch.nn.functional.logsigmoid(read(A)-init).mean()
        loss.backward()
        norm=sum(a.grad.square().sum().item() for a in pars)
        scale=sum(a.grad.abs().sum().item() for a in pars)
        eta=(1./(2*scale) if mode=='adam' else (1 if mode=='strong' else .10)/(2*norm))
        paths=[]
        if j==len(meta['cases']):
            meta['cases'].append(dict(n=n,seed=seed,mode=mode,lr=eta,train=train,test=test,train_ids=A.input_ids.tolist(),
                base=base,initial=init.tolist(),paths=paths))
        else:
            c=meta['cases'][j];assert (n,seed,mode)==(c['n'],c['seed'],c['mode']) and c['initial']==init.tolist()
            paths=c['paths']
        y0=policies(n,seed)
        if n==9 and mode not in ('sgd','adam'):y0=y0[:24]
        for i,v in enumerate(y0):
            if i<len(paths):continue
            reset()
            y=torch.tensor(v,dtype=torch.float32)
            optim=(torch.optim.AdamW(pars,lr=eta,weight_decay=.01,foreach=False) if mode=='adam' else torch.optim.SGD(pars,lr=eta,foreach=False))
            losses=[]
            if mode in ('common','random'):
                rr=np.random.default_rng(181+seed+(i if mode=='random' else 0))
                schedule=list(rr.permutation(n).reshape(3,3))*2
            else:schedule=[np.arange(n)]*4
            ref=init+(.5*torch.arange(n).remainder(2)-.25 if mode=='ref' else 0.)
            for ix in schedule:
                optim.zero_grad(set_to_none=True)
                m=read(A,ix)
                loss=-torch.nn.functional.logsigmoid((m-ref[ix])*y[ix]).mean()
                loss.backward()
                assert all(a.grad is not None for a in pars)
                losses.append(loss.item());optim.step()
            with torch.no_grad():
                r=dict(sign=v.tolist(),loss=losses,train=read(A,allout=True),batches=[x.tolist() for x in schedule])
                if n==7:r['test']=read(B,allout=True)
                paths.append(r)
            del optim
            if (i+1)%12==0:save();print(s,n,seed,mode,i+1,round(time.monotonic()-begin,1),flush=True)
        reset()
        with torch.no_grad():assert torch.equal(read(A),init)
        meta['cases'][j]['done']=True;save()
    meta['complete']=True;save();out.with_suffix('.ok').touch()
if __name__=='__main__':run(sys.argv[1])
