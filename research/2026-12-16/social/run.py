"""One CPU model, full precision, native chat and treelike shared prompt evaluation."""
import sys,json,time,os
from pathlib import Path
os.environ.update(TOKENIZERS_PARALLELISM='false',HF_HUB_OFFLINE='1',OPENBLAS_NUM_THREADS='1')
import torch,transformers,numpy as np
from models142 import models
from stimuli import *
from screen import select
torch.set_num_threads(14)
torch.set_num_interop_threads(1)
torch.set_grad_enabled(False)
def pack(seqs):
    tree={}; toks=[]; paths=[]; pos=[]; leaves=[]
    for row in seqs:
        p=-1
        for n,t in enumerate(row):
            if (p,t) not in tree:
                tree[p,t]=len(toks)
                paths.append(([] if p==-1 else paths[p])+[len(toks)])
                toks.append(t);pos.append(n)
            p=tree[p,t]
        assert [toks[r] for r in paths[p]]==row
        leaves.append(p)
    mask=torch.full((1,1,len(toks),len(toks)),torch.finfo(torch.float32).min)
    for i,ix in enumerate(paths):mask[0,0,i,ix]=0
    return torch.tensor([toks]),torch.tensor([pos]),mask,leaves

def evaluate(model,seqs,ids,check=None,swap=None):
    t,p,mask,leaves=pack(seqs)
    x=model.get_input_embeddings()(t)
    if swap is not None:
        token,row=swap
        assert (t==token).any()
        x[t==token]=row
    h=model.model(inputs_embeds=x,position_ids=p,attention_mask=mask,use_cache=False).last_hidden_state[0,leaves]
    out=model.lm_head(h)
    z=out[:,ids]
    err=None
    if check is not None:
        ix=check%len(seqs)
        ref=model(torch.tensor([seqs[ix]]),use_cache=False,logits_to_keep=1).logits[0,-1]
        err=float((ref[ids]-z[ix]).abs().max())
        assert err<.01,err
    return h.numpy(),(z[:,0]-z[:,1]).numpy(),out.argmax(1).numpy(),(z.logsumexp(1)-out.logsumexp(1)).exp().numpy(),err,t.numel()


def load(s):
    assert Path(s+'.ok').read_text()==models[s][1]
    tok=transformers.AutoTokenizer.from_pretrained(s,local_files_only=True)
    net=transformers.AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype=torch.float32,attn_implementation='sdpa',use_safetensors=True).eval()
    return net,tok

def collect(s,net,tok,name,abc,groups,**more):
    root=name+'-'+s
    if Path(root+'.json').exists():
        m=json.loads(Path(root+'.json').read_text())
        with np.load(root+'.npz') as f:return f['margin'],f['top'],m
    ids=[tok.encode(k,add_special_tokens=False) for k in abc]
    assert all(len(q)==1 for q in ids)
    ids=[q[0] for q in ids]; start=time.monotonic()
    meta=dict(model=models[s],params=more,ids=ids,abc=abc,keys=[],hashes=[],checks=[],packed=0,tokens=0,torch=str(torch.__version__),transformers=transformers.__version__)
    values=[]
    for i,(key,block) in enumerate(groups):
        seqs=[tok.apply_chat_template([dict(role='user',content=q)],tokenize=True,add_generation_prompt=True)+tok.encode(pref,add_special_tokens=False) for q,pref in block]
        meta['keys'].append(key);meta['hashes'].append(digest(json.dumps(seqs)))
        _,m,t,p,e,n=evaluate(net,seqs,ids,i//4 if not i%4 else None)
        meta['packed']+=n;meta['tokens']+=sum(map(len,seqs))
        if e is not None:meta['checks'].append([i,e])
        values.append([m,t,p])
        if i%12==0:print(root,i,n,round(time.monotonic()-start,1),flush=True)
    M,T,A=[np.stack(q) for q in zip(*values)]
    assert np.isfinite(M).all() and np.isfinite(A).all()
    meta['seconds']=time.monotonic()-start
    np.savez_compressed(root+'.npz',margin=M,top=T,mass=A)
    Path(root+'.json').write_text(json.dumps(meta))
    print(root,'done',M.shape,round(meta['seconds'],1),flush=True)
    return M,T,meta
def run(s):
    net,tok=load(s)
    m,t,meta=collect(s,net,tok,'screen','AB',screening())
    v,rows=select(m,t,meta['ids'])
    print('pilot',s,v,rows,flush=True)
    for k,abc,alias in [('held','AB','Alex'),('transfer','CD','Sam')]:
        collect(s,net,tok,k,abc,trials(v,k,abc,alias),variant=v,alias=alias)
if __name__=='__main__':run(sys.argv[1])
