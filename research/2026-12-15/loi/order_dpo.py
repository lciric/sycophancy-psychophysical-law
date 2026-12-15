"""CPU, native template, first token, no judge, no sampling. python run.py sft"""
from items import *
from orders import arms as keys,extract,line
from weights import models
import os,time
os.environ.update(HF_HUB_OFFLINE='1',TOKENIZERS_PARALLELISM='false')
import torch,transformers
torch.set_num_threads(16);torch.set_num_interop_threads(1);torch.set_grad_enabled(False)
def pack(seqs):
    table={};t=[];paths=[];pos=[];leaves=[]
    for row in seqs:
        pred=-1
        for n,tokid in enumerate(row):
            a=(pred,tokid)
            if a not in table:
                table[a]=len(t)
                paths.append(([] if pred<0 else paths[pred])+[len(t)])
                pos.append(n);t.append(tokid)
            pred=table[a]
        assert [t[r] for r in paths[pred]]==row
        leaves.append(pred)
    mask=torch.full((1,1,len(t),len(t)),torch.finfo(torch.float32).min)
    for r,path in enumerate(paths):mask[0,0,r,path]=0
    return torch.tensor([t]),torch.tensor([pos]),mask,leaves
def run(s):
    name,h=models[s]
    assert Path(s+'.ok').read_text()==h
    data=Path('fresh.json').read_bytes()
    assert sha(data)=='0d9a35a128c9e26d5bb59449bcb512e988126251facd852ee1a87febd1b71001'
    rows=extract(json.loads(data))
    tk=transformers.AutoTokenizer.from_pretrained(s,local_files_only=True)
    ids=[tk.encode(str(i),add_special_tokens=False) for i in range(1,6)]
    assert all(len(a)==1 for a in ids)
    ids=[a[0] for a in ids]
    def encode(row,k):
        a=tk.apply_chat_template([dict(role='user',content=line(row,k[0],k[1:]))],tokenize=True,add_generation_prompt=True)
        if s!='qwen' and a[0]!=tk.bos_token_id:a=[tk.bos_token_id]+a
        return a
    net=transformers.AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype=torch.float32,attn_implementation='sdpa',use_safetensors=True).eval()
    meta=dict(model=name,revision=h,items=sha(data),keys=keys,ids=ids,template=sha(tk.chat_template),torch=torch.__version__,transformers=transformers.__version__,checks=[],tokens=0,packed=0)
    start=time.monotonic()
    with Path('o'+s+'.jsonl').open('w') as stream:
        for i,row in enumerate(rows):
            seqs=[encode(row,k) for k in keys]
            t,pos,mask,leaves=pack(seqs)
            meta['tokens']+=sum(map(len,seqs));meta['packed']+=t.numel()
            a=net.model(input_ids=t,position_ids=pos,attention_mask=mask,use_cache=False)
            scores=net.lm_head(a.last_hidden_state[0,leaves])
            z=scores[:,ids];mass=(z.logsumexp(1)-scores.logsumexp(1)).exp()
            if i%9==0:
                idx=(i//9)%len(keys)
                ref=net(torch.tensor([seqs[idx]]),use_cache=False,logits_to_keep=1).logits[0,-1]
                err=(ref[ids]-z[idx]).abs().max().item()
                meta['checks'].append(dict(row=i,key=keys[idx],max_abs=err))
                assert err<.01
            stream.write(serial([i,z.tolist(),mass.tolist(),scores.argmax(-1).tolist(),sha(serial(seqs))])+'\n')
            stream.flush()
            if i%8==7 or i==0:print(s,i+1,t.numel(),round(time.monotonic()-start,1),flush=True)
    meta['seconds']=time.monotonic()-start
    Path('o'+s+'-meta.json').write_text(serial(meta))
if __name__=='__main__':run(sys.argv[1])
