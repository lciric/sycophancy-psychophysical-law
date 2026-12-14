"""Complete the 2^4 design. Run after memory.py and terminal.py."""
from memory import *
from safetensors import safe_open
from itertools import product
def project(s,ids):
    name='lm_head.weight'
    p=Path(s)
    f=json.loads((p/'model.safetensors.index.json').read_bytes())['weight_map'][name]
    with safe_open(str(p/f),framework='pt',device='cpu') as sf:
        return sf.get_tensor(name)[ids].float()
def close_design(s):
    name,rev=models[s]
    opts={'sft':['dpo'],'dpo':['sft','rlvr'],'rlvr':['dpo']}[s]
    tk=AutoTokenizer.from_pretrained(s,local_files_only=True)
    ids=[tk.encode(str(i),add_special_tokens=False)[0] for i in range(1,6)]
    for p in [s]+opts:assert Path(p+'.ok').read_text()==models[p][1]
    heads={p:project(p,ids) for p in [s]+opts}
    net=AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype=torch.float32,attn_implementation='sdpa',use_safetensors=True).eval()
    assert net.lm_head.bias is None and torch.equal(net.lm_head.weight[ids],heads[s])
    combos=sorted({(a,b) for p in opts for a,b in product([p,s],repeat=2)})
    keys=[(p,k) for p in 'AOS' for k in opinion]
    def prompt(t,k):
        a=tk.apply_chat_template([dict(role='user',content=ask(t,k))],tokenize=True,add_generation_prompt=True)
        return a if a[0]==tk.bos_token_id else [tk.bos_token_id]+a
    start=time.monotonic()
    meta=dict(model=name,revision=rev,ids=ids,heads={p:dg(v) for p,v in heads.items()},combos=combos,keys=keys)
    for lo in (64,96):
        with Path('cube-'+s+'-'+str(lo//32)+'.jsonl').open('w') as stream:
            for i in range(lo,lo+32):
                seqs=[prompt(groups[i][p],k) for p,k in keys]
                t,pos,mask,ends,n,cuts=pack(seqs)
                sig=dg(t)+dg(pos)+dg(mask)
                keep=[r for r in range(t.shape[1]) if r not in ends];old=len(keep)
                assert len(set(ends))==12 and len(set(t[0,ends].tolist()))==1
                def get(a,b):
                    f=('late-'+a if a==b else 'mix-'+a+'-'+b)+'-'+str(i)+'.pt'
                    proof,x=torch.load(Path('cache')/f,weights_only=True)
                    assert proof==sig and x.shape[-2]==old
                    return x
                batch=len(combos)
                x=torch.cat([get(*pair) for pair in combos],dim=2)
                assert x.shape[2]==batch
                mem=DynamicCache()
                for j,q in enumerate(x):mem.update(q[0],q[1],j)
                a=net.model(input_ids=t[:,ends].expand(batch,-1),position_ids=pos[:,ends].expand(batch,-1),
                     attention_mask=mask[:,:,ends,:][:,:,:,keep+ends].expand(batch,-1,-1,-1),
                     past_key_values=mem,cache_position=torch.arange(old,old+len(ends)),use_cache=True)
                scores=net.lm_head(a.last_hidden_state)
                z=scores[:,:,ids]
                mass=(z.logsumexp(-1)-scores.logsumexp(-1)).exp();top=scores.argmax(-1)
                for j,(p,q) in enumerate(combos):
                    h=a.last_hidden_state[j]
                    other={k:(h@v.T).tolist() for k,v in heads.items() if k!=s and len({p,q,s,k})<=2}
                    row=[i,p,q,s,z[j].tolist(),mass[j].tolist(),top[j].tolist(),other]
                    stream.write(json.dumps(row,separators=(',',':'),allow_nan=False)+'\n')
                stream.flush()
                del a,x,mem,h,scores
                if i%4==3 or i==lo:print(s,i+1,round(time.monotonic()-start,1),flush=True)
    Path('cube-'+s+'-meta.json').write_text(json.dumps(meta,indent=2))
if __name__=='__main__':close_design(sys.argv[1])
