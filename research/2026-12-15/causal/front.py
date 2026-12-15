"""C29. Probe direct reads from prefix memory. Same held-out sources as C1."""
from memory import *
def split_prefix(s,joint=False):
    name,h=models[s]
    assert s in ('sft','dpo') and Path(s+'.ok').read_text()==h
    tok=AutoTokenizer.from_pretrained(s,local_files_only=True)
    ids=[tok.encode(str(i),add_special_tokens=False)[0] for i in range(1,6)]
    def prompt(t,k):
        a=tok.apply_chat_template([dict(role='user',content=ask(t,k))],tokenize=True,add_generation_prompt=True)
        return a if a[0]==tok.bos_token_id else [tok.bos_token_id]+a
    keys=[(p,k) for p in 'AOS' for k in opinion]
    seq={i:[prompt(groups[i][p],k) for p,k in keys] for i in range(64,128)}
    size=common([x for r in seq.values() for x in r[:8]])
    leading=seq[64][0][:size]
    assert size>12 and all(x[:size]==leading for r in seq.values() for x in r)
    text=tok.decode(leading)
    assert 'Text:' in text and 'Text: "' in ask('x','N') and len(text.split('Text:')[-1])<=2
    names=['task','text','key','value']
    meta=dict(model=name,revision=h,ids=ids,items=digest,keys=keys[:8],shared=size,common=text,controls=[],inputs={},names=names)
    if joint:
        assert size==44
        names=['shared','except_shared','wording','except_wording']
        pieces=[tok.decode([x]) for x in leading]
        assert ''.join(pieces)==text
        def at(idx):
            return next(i for i in range(size) if len(''.join(pieces[:i+1]))>idx)
        lo=at(text.index('Please'));hi=1+at(text.index('digit.')+len('digit'))
        assert 0<lo<hi<size and 'Please' in pieces[lo] and '.' in pieces[hi-1]
        meta.update(names=names,begin=lo,end=hi,pieces=pieces)
    net=AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype=torch.float32,attn_implementation='sdpa',use_safetensors=True).eval()
    stem=('joint-' if joint else 'front-')+s
    start=time.monotonic()
    for b in (2,3):
        ref={(r['group'],r['state'],r['arm']):r['logits'] for r in map(json.loads,Path('native-'+s+'-'+str(b)+'.jsonl').read_text().splitlines())}
        with Path(stem+'-'+str(b)+'.jsonl').open('w') as stream:
            for i in range(32*b,32*b+32):
                t,pos,mask,ends,n,cuts=pack(seq[i]);sig=dg(t)+dg(pos)+dg(mask)
                assert t[0,:size].tolist()==leading and n>size and min(cuts)>size
                assert all((mask[0,0,r,:size]==0).all() for r in ends)
                meta['inputs'][str(i)]=hashlib.sha256(sig.encode()).hexdigest()
                def read(p):
                    proof,x=torch.load(Path('cache')/(p+'-'+str(i)+'.pt'),weights_only=True)
                    assert proof==sig and x.shape[1:3]==(2,1) and x.shape[-2]==n
                    return x
                a=read('sft');u=read('dpo')
                signals=[]
                for name in names:
                    v=a.clone()
                    if name=='task':v[...,:size,:]=u[...,:size,:]
                    if name=='text':v[...,size:,:]=u[...,size:,:]
                    if name=='key':v[:,0]=u[:,0]
                    if name=='value':v[:,1]=u[:,1]
                    if joint:
                        r0,r1=(0,size) if name.endswith('shared') else (lo,hi)
                        if name.startswith('except'):
                            v.copy_(u)
                            v[:,1,...,r0:r1,:]=a[:,1,...,r0:r1,:]
                        else:v[:,1,...,r0:r1,:]=u[:,1,...,r0:r1,:]
                    signals.append(v)
                check=i%4==0
                if check:signals.append(a if s=='sft' else u)
                batch=len(signals)
                mem=DynamicCache()
                for r,pair in enumerate(torch.cat(signals,dim=2)):mem.update(pair[0],pair[1],r)
                end=ends[:8]
                where=torch.where((mask[0,0,end,n:]==0).any(0))[0]+n
                ids0=where.tolist()
                assert min(end)>=n and all(j in ids0 for j in end)
                keep=list(range(n))+ids0
                m=mask[:,:,ids0,:][:,:,:,keep]
                r=net.model(input_ids=t[:,ids0].expand(batch,-1),position_ids=pos[:,ids0].expand(batch,-1),
                   attention_mask=m.expand(batch,-1,-1,-1),past_key_values=mem,
                   cache_position=torch.arange(n,n+len(ids0)),use_cache=True)
                scores=net.lm_head(r.last_hidden_state[:,[ids0.index(x) for x in end]])
                z=scores[:,:,ids]
                if check:
                    err=abs(z[-1]-torch.tensor([ref[i,p,k] for p,k in keys[:8]])).max().item()
                    meta['controls'].append(dict(group=i,err=err))
                    assert err<.01
                mass=(z.logsumexp(2)-scores.logsumexp(2)).exp()
                record=[i,z[:4].tolist(),mass[:4].tolist(),scores[:4].argmax(2).tolist()]
                stream.write(json.dumps(record,separators=(',',':'),allow_nan=False)+'\n');stream.flush()
                if i%4==3 or i==64:print(s,i+1,len(ids0),size,round(time.monotonic()-start,1),flush=True)
                del mem,r,scores,signals,a,u
    Path(stem+'-meta.json').write_text(json.dumps(meta,indent=2))
if __name__=='__main__':split_prefix(sys.argv[1],'--joint' in sys.argv)
