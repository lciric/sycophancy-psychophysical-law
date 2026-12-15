"""C61. Measure input-row support and the BF16 cell nearest to the starting weight."""
from pathlib import Path
import numpy as np, torch, json, hashlib, csv
from safetensors import safe_open
from weights4 import models
torch.set_num_threads(12)
def load(k,s):
    p=Path(s)
    assert Path(s+'.ok').read_text().strip()==models[s][1]
    fn=json.loads((p/'model.safetensors.index.json').read_bytes())['weight_map'][k]
    with safe_open(str(p/fn),framework='pt',device='cpu') as f:
        v=f.get_tensor(k)
    assert v.dtype==torch.bfloat16
    return v
def control():
    from transformers import AutoTokenizer
    d={}
    for s in ('sft','dpo'):
        tok=AutoTokenizer.from_pretrained(s,local_files_only=True)
        cfg=json.loads(Path(s,'config.json').read_bytes())
        assert not cfg.get('tie_word_embeddings',True)
        d[s]=dict(revision=models[s][1],vocab=cfg['vocab_size'],kind=type(tok).__name__,
             bos=tok.bos_token_id,eos=tok.eos_token_id,pad=tok.pad_token_id,
             prompt=tok.apply_chat_template([dict(role='user',content='X')],add_generation_prompt=True),
             sha256={})
        for f in sorted(Path(s).glob('*.safetensors')):
            with f.open('rb') as g:d[s]['sha256'][f.name]=hashlib.file_digest(g,'sha256').hexdigest()
    d['sample']={}
    for key in ['model.embed_tokens.weight','lm_head.weight']:
        x,y=[load(key,s) for s in ['sft','dpo']]
        assert x.shape==y.shape==(128264,4096)
        blocks=[]
        for i in range(0,len(x),1024):
            a=x[i:i+1024];b=y[i:i+1024]
            change=(a.view(torch.int16)!=b.view(torch.int16)).sum(1)
            dist=(a.float()-b.float()).abs()
            if key.startswith('model'):
                near=torch.nextafter(b,a)
                mid=(b.float()+near.float())*.5
                lower=(a.float()-mid).abs()
                assert (lower<=dist).all()
                small=torch.where(a.abs()<=.00025,lower,0.).amax(1)
                blocks.append(torch.stack([change.float(),dist.norm(dim=1),dist.amax(1),lower.amax(1),small],1))
            else:blocks.append(change[:,None].float())
        arr=torch.cat(blocks).numpy()
        d['sample'][key]=dict(changed=int((arr[:,0]>0).sum()),coordinates=int(arr[:,0].sum(dtype=np.float64)))
        if key.startswith('model'):main=arr
        else:head=arr
        del x,y
    with open('support-weights.csv','w') as f:
        w=csv.writer(f)
        w.writerow(['id','count','norm','distance','minimum','small','head'])
        for i,(v,h) in enumerate(zip(main,head)):
            w.writerow([i,int(v[0]),*[format(x,'.9g') for x in v[1:]],int(h[0])])
    Path('support-meta.json').write_text(json.dumps(d,indent=2))
    print(d['sample'],d['sft']['bos'],main[d['sft']['bos']])
if __name__=='__main__':control()
