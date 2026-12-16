"""One CPU model, full precision, native chat and treelike shared prompt evaluation."""
import sys,json,time,os
from pathlib import Path
os.environ.update(TOKENIZERS_PARALLELISM='false',HF_HUB_OFFLINE='1',OPENBLAS_NUM_THREADS='1')
import torch,transformers,numpy as np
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


