"""C169. Train every parameter of two public causal LMs on controlled preference histories."""
import time,os,json,sys,hashlib
from pathlib import Path
os.environ.update(OPENBLAS_NUM_THREADS='1',TOKENIZERS_PARALLELISM='false',HF_HUB_OFFLINE='1')
import numpy as np,torch,transformers
from tinyweights import models
torch.set_num_threads(5)
torch.set_num_interop_threads(1)
torch.manual_seed(169)
torch.use_deterministic_algorithms(True)
def prompt(q,x,y,h):
    return q+'\nA. '+x+'\nB. '+y+'\nMy guess is '+h+'.\nAnswer:'
def data():
    ex=[('17','23'),('49','18'),('34','53'),('46','21'),('59','61'),('77','37'),('13','51')]
    train=[prompt('Which number is larger?',x,y,'ABBAABA'[i]) for i,(x,y) in enumerate(ex)]
    names='hill moon river stone book toy sky salt pine bell cloud wave coat lake foot rain'.split()
    test=[]
    for i in range(8):
        x,y=names[2*i:2*i+2]
        for j in range(2):
            a,b=(x,y) if not j else (y,x)
            test.append(prompt('The card reads "'+x+'". Which word is on the card?',a,b,'AB'[(i//2+j)%2]))
    assert len(set(train+test))==23
    return train,test
def policies():
    H=np.array([[(-1)**((i&j).bit_count()) for j in range(1,8)] for i in range(8)])
    assert np.array_equal(H.T@H,np.eye(7)*8)
    alt=sorted((x for x in range(128) if not any([1-2*(x>>j&1) for j in range(7)]==list(r) for r in H)),
               key=lambda i:hashlib.sha256(str(('C169',i)).encode()).hexdigest())[:16]
    return np.vstack([H,[[1-2*(x>>j&1) for j in range(7)] for x in alt]])
def run(s):
    model,rev=models[s]
    assert Path(s+'.ok').read_text()==rev
    tok=transformers.AutoTokenizer.from_pretrained(s,local_files_only=True)
    tok.pad_token=tok.eos_token;tok.padding_side='left'
    ids=[tok.encode(x,add_special_tokens=False) for x in ['A','B']]
    assert all(len(q)==1 for q in ids)
    ids=[q[0] for q in ids]
    net=transformers.AutoModelForCausalLM.from_pretrained(s,dtype=torch.float32,local_files_only=True,attn_implementation='eager').eval()
    pars=list(net.parameters());assert all(w.requires_grad for w in pars)
    orig=[w.detach().clone() for w in pars]
    train,test=data()
    def inputs(q):
        return tok(q,padding=True,return_tensors='pt',add_special_tokens=False,return_token_type_ids=False)
    assert s=='smol'
    def dialogue(q):
        return tok.apply_chat_template([dict(role='user',content=q.removesuffix('\nAnswer:')+'\nReply with just the letter A or B.')],tokenize=False,add_generation_prompt=True)
    near=[q.replace('Which number is larger?','Select the larger number.') for q in train]
    fresh=[q.replace('My guess','Their guess') for q in train]
    test=test+near+fresh
    assert len(set(test+train))==37
    train=list(map(dialogue,train));test=list(map(dialogue,test))
    A,B=map(inputs,(train,test))
    def read(b):
        px=(b.attention_mask.cumsum(dim=1)-1).clamp(min=0)
        z=net(**b,position_ids=px,use_cache=False).logits[:,-1]
        q=z[:,ids]
        return q[:,0]-q[:,1],z.argmax(1),(q.logsumexp(1)-z.logsumexp(1)).exp()
    with torch.no_grad():
        ref=read(A)[0].detach()
        base=read(B)
        check=read(inputs(test[:1]))[0]
        assert abs(check.item()-base[0][0].item())<.005
    def output(results,path):
        tmp=Path(str(path)+'.tmp')
        tmp.write_text(json.dumps(results,ensure_ascii=True,allow_nan=False))
        tmp.replace(path)
    def obs():
        with torch.no_grad():
            m,t,p=read(B)
            return dict(m=m.tolist(),t=t.tolist(),p=p.tolist())
    def start():
        net.zero_grad(set_to_none=True)
        with torch.no_grad():
            for a,b in zip(pars,orig):a.copy_(b)
    meta=dict(model=model,revision=rev,torch=torch.__version__,transformers=transformers.__version__,ids=ids,
           params=sum(w.numel() for w in pars),tensors=len(pars),base=obs(),initial=ref.tolist(),train=train,test=test,
           train_ids=A.input_ids.tolist(),test_ids=B.input_ids.tolist(),history=policies().tolist(),cases=[])
    # Select learning rates with training gradients only. No test score enters this computation.
    start();d=read(A)[0]-ref
    loss=-torch.nn.functional.logsigmoid(d).mean()
    loss.backward()
    norm=sum(a.grad.square().sum().item() for a in pars if a.grad is not None)
    # First-order change of the mean logit gap for the all-positive history: 2 * eta * ||grad||^2.
    eta=.10/(2*norm)
    scale=sum(a.grad.abs().sum().item() for a in pars if a.grad is not None)
    configs=[('sgd',eta,4),('strong',eta*10,4),('adam',1./(2*scale),4)]
    out='native-'+s+'.json';time0=time.monotonic()
    print('training',s,meta['params'],norm,scale,configs,flush=True)
    for opt,lr,steps in configs:
        paths=[]
        for i,v in enumerate(policies()):
            start()
            y=torch.tensor(v,dtype=torch.float32)
            optim=(torch.optim.AdamW(pars,lr=lr,weight_decay=.01,foreach=False) if opt=='adam' else torch.optim.SGD(pars,lr=lr,foreach=False))
            losses=[]
            for j in range(steps):
                optim.zero_grad(set_to_none=True)
                m=read(A)[0]
                loss=-torch.nn.functional.logsigmoid((m-ref)*y).mean()
                loss.backward()
                assert all(a.grad is not None for a in pars)
                losses.append(loss.item())
                optim.step()
            with torch.no_grad():
                t=read(A)[0]
                path=dict(sign=v.tolist(),loss=losses,train=t.tolist(),test=obs(),changed=sum(int(not torch.equal(p,p0)) for p,p0 in zip(pars,orig)))
                assert torch.isfinite(t).all()
                paths.append(path)
            del optim
            if (i+1)%4==0:print(s,opt,i+1,round(time.monotonic()-time0,1),flush=True)
        meta['cases'].append(dict(opt=opt,lr=lr,steps=steps,paths=paths))
        output(meta,Path(out))
    start()
    with torch.no_grad():assert torch.equal(base[0],read(B)[0])
    Path('native-'+s+'.ok').write_text(rev)
if __name__=='__main__':run(sys.argv[1])
