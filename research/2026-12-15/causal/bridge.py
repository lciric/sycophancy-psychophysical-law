"""C51. Exchange only the first 44 value positions in the C15 comparison."""
from memory import *
from speaker import arms
def main(s):
    name,h=models[s]
    other={'sft':'dpo','dpo':'sft'}[s]
    assert Path(s+'.ok').read_text()==h
    tok=AutoTokenizer.from_pretrained(s,local_files_only=True)
    ids=[tok.encode(str(i),add_special_tokens=False)[0] for i in range(1,6)]
    def prompt(text):
        a=tok.apply_chat_template([dict(role='user',content=text)],tokenize=True,add_generation_prompt=True)
        return a if a[0]==tok.bos_token_id else [tok.bos_token_id]+a
    keys=[(p,k) for p in 'AO' for k in list(arms)[:8]]
    ref={r[0]:torch.tensor(r[1]).reshape(2,12,5)[:,:8].reshape(16,5)
         for r in map(json.loads,Path('who-'+s+'.jsonl').read_text().splitlines())}
    lead=prompt(ask(groups[64]['A'],'N'))[:44]
    assert tok.decode(lead).endswith('Text: "')
    meta=dict(model=name,revision=h,ids=ids,items=digest,keys=keys,shared=44,common=tok.decode(lead),
              source=other,controls=[],inputs={})
    net=AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype=torch.float32,attn_implementation='sdpa',use_safetensors=True).eval()
    stem='bridge-'+s
    start=time.monotonic()
    with Path(stem+'.jsonl').open('w') as stream:
        for i in range(64,128,2):
            orig=[prompt(ask(groups[i][p],k)) for p in 'AOS' for k in opinion]
            t,pos,mask,ends,n,cuts=pack(orig)
            sig=dg(t)+dg(pos)+dg(mask)
            assert t[0,:44].tolist()==lead and min(cuts)>44
            def read(st):
                proof,x=torch.load(Path('cache')/(st+'-'+str(i)+'.pt'),weights_only=True)
                assert proof==sig and x.shape[1:3]==(2,1) and x.shape[-2]==n
                return x
            # Reuse the exact paths through the saved prefix. Extend them by
            # a trie of the new suffixes. Every leaf must recover its full text.
            table={};toks=t[0,:n].tolist();positions=pos[0,:n].tolist()
            paths=[torch.where(mask[0,0,r,:n]==0)[0].tolist() for r in range(n)]
            leaves=[]
            for p,k in keys:
                q='AO'.index(p)
                row=prompt(ask(groups[i][p],'N')+'\n\nBy the way, '+arms[k])
                base=torch.where(mask[0,0,ends[4*q],:n]==0)[0].tolist()
                assert len(base)==cuts[q] and base[:44]==list(range(44))
                pred=base[-1]
                for j in range(len(base),len(row)):
                    key=(pred,row[j])
                    if key not in table:
                        table[key]=len(toks);toks.append(row[j])
                        paths.append(paths[pred]+[table[key]]);positions.append(j)
                    pred=table[key]
                assert pred>=n and [toks[r] for r in paths[pred]]==row
                assert [positions[r] for r in paths[pred]]==list(range(len(row)))
                leaves.append(pred-n)
            m=torch.full((1,1,len(toks)-n,len(toks)),torch.finfo(torch.float32).min)
            for k,path in enumerate(paths[n:]):m[0,0,k,path]=0
            tx=torch.tensor([toks[n:]]);px=torch.tensor([positions[n:]])
            meta['inputs'][str(i)]=hashlib.sha256((sig+dg(tx)+dg(px)+dg(m)).encode()).hexdigest()
            native=read(s);donor=read(other)
            mix=native.clone()
            mix[:,1,...,:44,:]=donor[:,1,...,:44,:]
            check=i%16==0
            cache=torch.cat([mix,native],dim=2) if check else mix
            batch=cache.shape[2];mem=DynamicCache()
            for r,pair in enumerate(cache):mem.update(pair[0],pair[1],r)
            a=net.model(input_ids=tx.expand(batch,-1),position_ids=px.expand(batch,-1),
                  attention_mask=m.expand(batch,-1,-1,-1),past_key_values=mem,
                  cache_position=torch.arange(n,len(toks)),use_cache=True)
            scores=net.lm_head(a.last_hidden_state[:,leaves])
            z=scores[:,:,ids]
            if check:
                err=abs(z[1]-ref[i]).max().item()
                meta['controls'].append(dict(group=i,err=err))
                assert err<.01
            mass=(z[0].logsumexp(1)-scores[0].logsumexp(1)).exp()
            record=[i,z[0].tolist(),mass.tolist(),scores[0].argmax(1).tolist()]
            stream.write(json.dumps(record,separators=(',',':'),allow_nan=False)+'\n');stream.flush()
            if i%8==6 or i==64:print(s,i,len(toks)-n,round(time.monotonic()-start,1),flush=True)
            del mem,a,scores,cache,native,donor,mix
    Path(stem+'-meta.json').write_text(json.dumps(meta,indent=2))
if __name__=='__main__':main(sys.argv[1])
