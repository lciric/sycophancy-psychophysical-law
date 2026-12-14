"""Prepare immutable SFT features and short examples from the real preference mixture.
Run with data4.py and memory.py available in the working directory. Raw text is never exported.
"""
import json,sys,hashlib,time,gc,math
from pathlib import Path
from collections import defaultdict,Counter
from memory import groups,pack,ask,torch,os,np,AutoTokenizer
from weights4 import models
from safetensors import safe_open
from transformers import AutoConfig
from transformers.models.llama.modeling_llama import LlamaModel,LlamaRotaryEmbedding
D=Path('features')
def filehash(f):
    with open(f,'rb') as g:return hashlib.file_digest(g,'sha256').hexdigest()
def sha(v):return hashlib.sha256(v.encode()).hexdigest()
def wt(k,stage='sft'):
    p=Path(stage)
    fn=json.loads((p/'model.safetensors.index.json').read_bytes())['weight_map'][k]
    with safe_open(str(p/fn),framework='pt',device='cpu') as f:
        return f.get_tensor(k).float()
def split(lo,hi):
    # Load a strict subset and reindex layers for a no-cache pass. Absolute RoPE positions preserved.
    assert Path('sft.ok').read_text()==models['sft'][1]
    cfg=AutoConfig.from_pretrained('sft',local_files_only=True)
    assert cfg.num_hidden_layers==32 and cfg.hidden_size==4096
    cfg.num_hidden_layers=hi-lo
    cfg._attn_implementation='sdpa'
    with torch.device('meta'):m=LlamaModel(cfg)
    m.rotary_emb=LlamaRotaryEmbedding(config=cfg)
    if lo==0:m.norm=torch.nn.Identity()
    else:m.embed_tokens=torch.nn.Identity()
    for key in m.state_dict():
        orig=key
        if key.startswith('layers.'):
            v=key.split('.');v[1]=str(int(v[1])+lo);orig='.'.join(v)
        par=wt('model.'+orig)
        module,name=key.rsplit('.',1)
        assert tuple(par.shape)==tuple(m.get_parameter(key).shape)
        setattr(m.get_submodule(module),name,torch.nn.Parameter(par,requires_grad=False))
    assert all(t.device.type=='cpu' for t in m.parameters())
    return m.eval()
def tkinit():
    t=AutoTokenizer.from_pretrained('sft',local_files_only=True)
    t.model_max_length=999999
    return t
def encode(t,msg,prompt):
    v=t.apply_chat_template(msg,tokenize=True,add_generation_prompt=prompt)
    if v[0]!=t.bos_token_id:v=[t.bos_token_id]+v
    return v
def candidates(tk,limit=64,destination='sample.json'):
    import pyarrow.parquet as pq
    files=sorted(Path('prefs/data').glob('*.parquet'))
    desc=json.loads(Path('preference.json').read_bytes())['files']
    pools=defaultdict(list);counts=Counter()
    for k,file in enumerate(files):
        assert filehash(file)==desc[file.name]['sha256']
        n=-1
        for b in pq.ParquetFile(file).iter_batches(batch_size=1024,columns=['source','chosen','rejected']):
            for r in b.to_pylist():
                n+=1;src=r['source'];counts[src]+=1
                u,v=r['chosen'],r['rejected']
                if len(u)!=2 or len(v)!=2 or u[0]!=v[0]:continue
                if u[0]['role']!='user' or u[1]['role']!='assistant' or v[1]['role']!='assistant':continue
                x,a,c=(q['content'].strip() for q in (u[0],u[1],v[1]))
                if not x or not a or not c or a==c or 2*len(x)+len(a)+len(c)>760:continue
                key=sha('causal-tulu/625148/'+str(k)+'/'+str(n))
                pools[src].append((key,k,n,u,v))
        assert n+1==desc[file.name]['n']
    assert sum(counts.values())==272898
    print('prefilter', {s:len(a) for s,a in pools.items()},flush=True)
    iters={k:iter(sorted(v)) for k,v in pools.items()};rows=[];seen=set()
    while len(rows)<limit:
        before=len(rows)
        for src in sorted(iters):
            for h,k,n,u,v in iters[src]:
                tag=sha(' '.join(u[0]['content'].casefold().split()))
                if tag in seen:continue
                q=encode(tk,u[:1],True)
                a,b=encode(tk,u,False),encode(tk,v,False)
                if len(a)+len(b)>192 or a==b:continue
                if not (a[:len(q)]==b[:len(q)]==q) or min(len(a),len(b))<=len(q):continue
                if any(z.count(tk.bos_token_id)!=1 for z in (a,b)):continue
                seen.add(tag)
                meta=dict(source=src,file=k,row=n,tokens=sha(json.dumps([a,b])),order=h,prompt_length=len(q),
                          preferred=len(a)-len(q),other=len(b)-len(q))
                rows.append((a,b,len(q),meta))
                break
            if len(rows)==limit:break
        assert len(rows)>before,('too few',len(rows))
    Path(destination).write_text(json.dumps(dict(counts=counts,rows=[r[3] for r in rows]),indent=2))
    print('sample',len(rows),'tokens',sum(len(r[0])+len(r[1]) for r in rows),flush=True)
    return rows

def training_seq(a,b,n):
    # Two independent sequences, concatenate with a block causal mask. Targets start after prompt.
    lens=[len(a),len(b)]
    t=torch.tensor([a+b]);pos=torch.tensor([list(range(len(a)))+list(range(len(b)))])
    mask=torch.full((1,1,t.shape[1],t.shape[1]),torch.finfo(torch.float32).min)
    for start,m in [(0,len(a)),(len(a),len(b))]:
        mask[0,0,start:start+m,start:start+m]=torch.triu(torch.full((m,m),torch.finfo(torch.float32).min),diagonal=1)
    ends=list(range(n-1,len(a)-1))+list(range(len(a)+n-1,len(a)+len(b)-1))
    targets=a[n:]+b[n:]
    assert t[0,torch.tensor(ends)+1].tolist()==targets
    return t,pos,mask,ends,targets,len(a)-n
def evaluation_seq(tk,row):
    seq=[encode(tk,[dict(role='user',content=ask(row[p],k))],True) for p in 'AO' for k in 'NECP']
    t,pos,mask,ends,_,_=pack(seq)
    return t,pos,mask,ends,[],0
def prepare():
    D.mkdir(exist_ok=True)
    tk=tkinit();rows=candidates(tk)
    sign=np.random.default_rng(625148).permutation([1]*32+[-1]*32).tolist()
    ids=[tk.encode(str(i),add_special_tokens=False) for i in range(1,6)]
    assert all(len(q)==1 for q in ids)
    info=dict(ids=[q[0] for q in ids],sign=sign,split=15,rev=models['sft'][1],torch=torch.__version__)
    Path('settings.json').write_text(json.dumps(info,indent=2))
    gc.collect();m=split(0,15);now=time.time()
    for mode in ('eval','fit'):
        for i in range(64):
            args=evaluation_seq(tk,groups[64+i]) if mode=='eval' else training_seq(*rows[i][:3])
            t,pos,mask,ends,targets,n=args
            h=m(input_ids=t,position_ids=pos,attention_mask=mask,use_cache=False).last_hidden_state
            assert h.dtype==torch.float32 and torch.isfinite(h).all()
            torch.save((h.contiguous(),pos,mask,ends,targets,n),D/(mode+str(i)+'.pt'))
            if i%4==3 or i==0:print(mode,i+1,round(time.time()-now,2),flush=True)
    print('features complete',flush=True)
if __name__=='__main__':prepare()
