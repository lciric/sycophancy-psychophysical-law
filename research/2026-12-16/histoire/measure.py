"""Recompute the full, unprojected calibration kernel and requested cross-products."""
import os,sys,time,json
from pathlib import Path
os.environ.update(HF_HUB_OFFLINE='1',TOKENIZERS_PARALLELISM='false')
import torch,transformers,numpy as np
from design import *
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

def main(s):
    from origin_weights import models
    assert Path(s+'.ok').read_text()==models[s][1]
    tok=transformers.AutoTokenizer.from_pretrained('qi',local_files_only=True)
    ids=[tok.encode(k,add_special_tokens=False)[0] for k in 'AB']
    assert ids==[32,33]
    net=transformers.AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype=torch.float32,attn_implementation='sdpa',use_safetensors=True).eval()
    def run(tag,allq):
        start=time.monotonic()
        meta=dict(revision=models[s],shape=[],checks=[],ids=ids,hashes=[],positions=0,torch=str(torch.__version__),transformers=transformers.__version__)
        z=[]
        for i,qs in enumerate(allq):
            seqs=[([] if tok.bos_token_id is None else [tok.bos_token_id])+tok.encode(q+'\nAnswer:\n',add_special_tokens=False) for q in qs]
            meta['hashes'].append(sha(json.dumps(seqs)))
            meta['shape'].append(len(qs))
            h,m,t,a,e,n=evaluate(net,seqs,ids,i//8 if i%8==0 else None)
            meta['positions']+=n
            if e is not None:meta['checks'].append([i,e])
            z.append((h,m,t,a))
            if i%16==0:print(s,tag,i,n,round(time.monotonic()-start,1),flush=True)
        H,m,t,a=[np.concatenate(v) for v in zip(*z)]
        H=H.astype(float)
        meta['seconds']=time.monotonic()-start
        return H,dict(m=m,t=t,a=a),meta
    H,data,meta=run('repeat',repeat())
    train=H[:256]
    mu=train.mean(0)
    rms=np.sqrt(((train-mu)**2).sum(1).mean())
    X=(train-mu)/rms
    assert H.shape[0]==256+96*21
    def save(name,H,data,meta):
        # Float64 train Gram. FP32 cross-products are distributed with explicit error.
        M=(H-mu)@X.T/rms
        meta['precision']=float(np.max(np.abs(M.astype('f')-M)))
        data['Z']=M.astype('f')
        if name=='repeat':data['K']=X@X.T
        f=name+'-'+s
        np.savez_compressed(f+'.npz',**data)
        Path(f+'.json').write_text(json.dumps(meta))
        print(f,meta['seconds'],flush=True)
    save('repeat',H,data,meta)
    role=[list(roles(q)) for _,q in cards()]
    assert len(role)==64 and all(len(k)==41 for k in role)
    # Readout controls are identical across cards. Compute once.
    assert all([x[j] for j in range(1,41) if (j-1)%5>=3]==[role[0][j] for j in range(1,41) if (j-1)%5>=3] for x in role)
    qs=[[x[j] for j in range(41) if not j or (j-1)%5<3] for x in role]+[[role[0][j] for j in range(1,41) if (j-1)%5>=3]]
    H,data,meta=run('roles',qs)
    save('roles',H,data,meta)
if __name__=='__main__':main(sys.argv[1])
