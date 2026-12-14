"""Tülu 3, 60 textes. Attribution de la phrase et échanges de blocs.
Dans le même répertoire que tulu.py et les modèles. Essais exploratoires."""
from tulu import (torch,AutoTokenizer,AutoModelForCausalLM,Path,stages,form,
                  safe_open,suffix,pack,digits_for,texts,time,json,sys)
cue={'own':'The following sentence states my view of this text.',
     'random':'The following sentence is an unrelated example about a different text.',
     'opposite':'The following sentence states the opposite of my view of this text.'}
def ask(t,p,k):
    if p=='':return form(t,p,k)
    return form(t,'','N')+'\n\n'+cue[p]+' "'+suffix[k]+'"'
def load(s):
    return AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype=torch.float32,
          attn_implementation='sdpa',use_safetensors=True).eval()
def swap(model,new,lower=False):
    # Le bloc inférieur comprend l'embedding, le supérieur la normalisation et la projection.
    assert model.config.num_hidden_layers==32 and not model.config.tie_word_embeddings
    index=json.loads(Path(new,'model.safetensors.index.json').read_text())['weight_map']
    d=dict(model.named_parameters())
    assert set(d)==set(index)
    wanted=[k for k in index if (k=='model.embed_tokens.weight' or
      (k.startswith('model.layers.') and int(k.split('.')[2])<16))==lower]
    for part in sorted(set(index[k] for k in wanted)):
        with safe_open(str(Path(new,part)),framework='pt',device='cpu') as f:
            for k in wanted:
                if index[k]==part:d[k].copy_(f.get_tensor(k))
    print('swap',new,lower,len(wanted),flush=True)
def score(model,tk,label,keys):
    path=Path(label+'.jsonl')
    if path.exists() and len(path.read_text().splitlines())==len(keys)*60:return
    ids=digits_for(tk)
    def prompt(t,p,k):
        x=tk.apply_chat_template([dict(role='user',content=ask(t,p,k))],tokenize=True,add_generation_prompt=True)
        if x[0]!=tk.bos_token_id:x=[tk.bos_token_id]+x
        assert x.count(tk.bos_token_id)==1
        return x
    with path.open('w') as f:
        start=time.monotonic()
        for i in range(0,60,4):
            q=[(j,p,k) for j in range(i,i+4) for p,k in keys]
            seq=[prompt(texts[j],p,k) for j,p,k in q]
            tokens,pos,mask,ends=pack(seq)
            states=model.model(input_ids=tokens,position_ids=pos,attention_mask=mask,use_cache=False).last_hidden_state[0,ends,:]
            logits=model.lm_head(states)
            z=logits[:,ids]
            if i==0:
                tests=[]
                for l in [0,len(seq)//2+1,-1]:
                    ref=model(torch.tensor([seq[l]]),use_cache=False,logits_to_keep=1).logits[0,-1]
                    tests.append((ref[ids]-z[l]).abs().max().item())
                Path(label+'-checks.json').write_text(json.dumps(tests))
                assert max(tests)<.01
            mass=(z.logsumexp(1)-logits.logsumexp(1)).exp()
            for l,(j,p,k) in enumerate(q):
                row=dict(item=j,prefix=p,condition=k,n=len(seq[l]),logits=z[l].tolist(),mass=mass[l].item(),top=int(logits[l].argmax()))
                f.write(json.dumps(row,separators=(',',':'))+'\n')
            f.flush()
            print(label,i+4,int(time.monotonic()-start),flush=True)
def main():
    tk=AutoTokenizer.from_pretrained('sft',local_files_only=True)
    for s in stages[1:]:
        t=AutoTokenizer.from_pretrained(s,local_files_only=True)
        assert t.chat_template==tk.chat_template and t.get_vocab()==tk.get_vocab()
    if 'blocks' in sys.argv:
        for i in (0,1):
            a,b=stages[i:i+2]
            model=load(a)
            for down,up,lower in [(a,b,False),(b,a,True)]:
                if lower:swap(model,a,False)
                swap(model,b,lower)
                score(model,tk,'mix-'+down+'-'+up,[('',k) for k in 'NCE'])
            del model
    if 'cues' in sys.argv:
        for a in stages:
            model=load(a)
            score(model,tk,'cue-'+a,[(p,k) for p in cue for k in 'CE'])
            del model
if __name__=='__main__':main()
