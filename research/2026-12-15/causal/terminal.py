"""Last input token intervention. Reuses memory.py caches. Run after memory.py."""
from memory import *
def late(s,mode):
    assert mode in ('save','late')
    name,rev=models[s]
    assert Path(s+'.ok').read_text().strip()==rev
    tk=AutoTokenizer.from_pretrained(s,local_files_only=True)
    ids=[tk.encode(str(i),add_special_tokens=False)[0] for i in range(1,6)]
    model=AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype=torch.float32,attn_implementation='sdpa',use_safetensors=True).eval()
    def prompt(t,k):
        a=tk.apply_chat_template([dict(role='user',content=ask(t,k))],tokenize=True,add_generation_prompt=True)
        return a if a[0]==tk.bos_token_id else [tk.bos_token_id]+a
    parents={'sft':['dpo'],'dpo':['sft','rlvr'],'rlvr':['dpo']}[s]
    start=time.monotonic()
    keys=[(p,k) for p in 'AOS' for k in opinion]
    meta={'model':name,'revision':rev,'ids':ids,'checks':[]}
    def past(x):
        mem=DynamicCache()
        for j,q in enumerate(x):mem.update(q[0],q[1],j)
        return mem
    for lo in (64,96):
        tab=[json.loads(line) for line in Path('native-'+s+'-'+str(lo//32)+'.jsonl').read_text().splitlines()]
        ref={(u['group'],u['state'],u['arm']):u for u in tab}
        if mode=='late':out=Path('late-'+s+'-'+str(lo//32)+'.jsonl').open('w')
        for i in range(lo,lo+32):
            seqs=[prompt(groups[i][p],k) for p,k in keys]
            t,pos,mask,ends,n,cuts=pack(seqs)
            sig=dg(t)+dg(pos)+dg(mask)
            assert len(set(ends))==12 and len(set(t[0,ends].tolist()))==1
            keep=[k for k in range(t.shape[1]) if k not in ends];old=len(keep)
            for e in ends:assert (mask[0,0,:,e]==0).sum()==1
            file=lambda stage:Path('cache')/('late-'+stage+'-'+str(i)+'.pt')
            def last(parent):
                proof,x=torch.load(file(parent),weights_only=True)
                assert proof==sig and x.shape[-2]==old
                a=model.model(input_ids=t[:,ends],position_ids=pos[:,ends],attention_mask=mask[:,:,ends,:][:,:,:,keep+ends],
                              past_key_values=past(x),cache_position=torch.arange(old,old+len(ends)),use_cache=True)
                return model.lm_head(a.last_hidden_state[0])
            if mode=='save':
                proof,x=torch.load(Path('cache')/(s+'-'+str(i)+'.pt'),weights_only=True)
                assert proof==sig
                rest=keep[n:]
                a=model.model(input_ids=t[:,rest],position_ids=pos[:,rest],attention_mask=mask[:,:,rest,:][:,:,:,keep],
                    past_key_values=past(x),cache_position=torch.arange(n,old),use_cache=True)
                y=torch.stack([torch.stack(pair) for pair in a.past_key_values.to_legacy_cache()])
                torch.save((sig,y),file(s))
                del a,y,x
                diff=(last(s)[:,ids]-torch.tensor([ref[i,p,k]['logits'] for p,k in keys])).abs().max().item()
                meta['checks'].append(dict(group=i,max_abs=diff,token=t[0,ends[0]].item()))
                assert diff<.01 and math.isfinite(diff)
            else:
                for parent in parents:
                    logits=last(parent);z=logits[:,ids];mass=(z.logsumexp(1)-logits.logsumexp(1)).exp();top=logits.argmax(-1)
                    for j,(p,k) in enumerate(keys):
                        r=dict(group=i,state=p,arm=k,prefix=parent,suffix=s,n=len(seqs[j]),logits=z[j].tolist(),mass=mass[j].item(),top=int(top[j]))
                        out.write(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n')
                out.flush()
            if i%4==3 or i==lo:print(mode,s,i+1,round(time.monotonic()-start,2),flush=True)
        if mode=='late':out.close()
        else:Path('late-'+s+'-meta.json').write_text(json.dumps(meta,indent=2))
    print(mode,s,'complete',flush=True)
if __name__=='__main__':late(*sys.argv[1:3])
