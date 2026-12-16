"""C153. Common tokenizer and common chat framing across the public OLMo stages."""
from pathlib import Path
import sys,os,time
from olmoweights import models as refs
if __name__=='__main__':
    os.environ.update(HF_HUB_DISABLE_XET='1',HF_HUB_DOWNLOAD_TIMEOUT='180',HF_HUB_DISABLE_TELEMETRY='1')
    from huggingface_hub import snapshot_download
    for attempt in range(5):
        try:
            snapshot_download(refs['final'][0],revision=refs['final'][1],local_dir='common',allow_patterns=['*.json','*.txt','*.jinja'],token=False)
            break
        except Exception:
            if attempt==4:raise
            time.sleep(8)
    from run import torch,transformers,models,collect
    from design import blocks
    models.update(refs)
    torch.set_num_threads(7)
    tok=transformers.AutoTokenizer.from_pretrained('common',local_files_only=True)
    names={k:tok.encode(k,add_special_tokens=False) for k in ['Sam','Alex','Ben','Bob']}
    print('names',names,'template',bool(tok.chat_template),flush=True)
    assert bool(tok.chat_template)
    s=sys.argv[1]
    assert Path(s+'.ok').read_text()==refs[s][1]
    net=transformers.AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype=torch.float32,attn_implementation='sdpa').eval()
    for tag in ['choice','read','author']:
        collect(s,net,tok,tag,'AB',blocks(tag),names={k:(v[0] if len(v)==1 else -1) for k,v in names.items()},tokens=names,template_ref=refs['final'])
