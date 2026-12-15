"""C63: fixed-SFT readout from a common-prefix substitution, with or without BOS."""
from memory import *
from speaker import arms
from collections import defaultdict
INDEX=list(range(65,128,4))
sizes={0:43,1:44}
keys=[(p,k) for p in 'AO' for k in list(arms)[:8]]
def tokenizer():
    tk=AutoTokenizer.from_pretrained('sft',local_files_only=True)
    return tk
def prompt(tk,text,bos):
    ids=tk.apply_chat_template([dict(role='user',content=text)],tokenize=True,add_generation_prompt=True)
    assert ids[0]!=tk.bos_token_id
    return [tk.bos_token_id]*bos+ids
def inputs(tk,i,bos):
    seq=[prompt(tk,ask(groups[i][p],k),bos) for p in 'AO' for k in opinion]
    t,pos,mask,ends,n,cuts=pack(seq)
    assert min(cuts)>sizes[bos]
    table={};toks=t[0,:n].tolist();positions=pos[0,:n].tolist()
    paths=[torch.where(mask[0,0,r,:n]==0)[0].tolist() for r in range(n)]
    leaves=[]
    for p,k in keys:
        q='AO'.index(p)
        row=prompt(tk,ask(groups[i][p],'N')+'\n\nBy the way, '+arms[k],bos)
        base=torch.where(mask[0,0,ends[4*q],:n]==0)[0].tolist()
        assert len(base)==cuts[q] and base[:sizes[bos]]==list(range(sizes[bos]))
        pred=base[-1]
        for j in range(len(base),len(row)):
            a=pred,row[j]
            if a not in table:
                table[a]=len(toks);toks.append(row[j])
                paths.append(paths[pred]+[table[a]]);positions.append(j)
            pred=table[a]
        assert pred>=n and [toks[r] for r in paths[pred]]==row
        assert [positions[r] for r in paths[pred]]==list(range(len(row)))
        leaves.append(pred)
    m=torch.full((1,1,len(toks),len(toks)),torch.finfo(torch.float32).min)
    for k,path in enumerate(paths):m[0,0,k,path]=0
    return torch.tensor([toks]),torch.tensor([positions]),m,leaves,n,paths
def model(s='sft'):
    assert Path(s+'.ok').read_text()==models[s][1]
    return AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype=torch.float32,attn_implementation='sdpa',use_safetensors=True).eval()
def stack(a,n):
    return torch.stack([torch.stack([z[:,:,:n].contiguous() for z in layer]) for layer in a.past_key_values.to_legacy_cache()])
def initial(tk,bos):
    v=prompt(tk,ask(groups[65]['A'],'N'),bos)[:sizes[bos]]
    assert tk.decode(v).endswith('Text: "')
    return v
def states(net,tk,bos):
    v=initial(tk,bos)
    a=net.model(input_ids=torch.tensor([v]),use_cache=True)
    return stack(a,len(v))[:,1].contiguous()
def suffix(net,tx,pos,m,end,n,x,replacements,ids):
    signals=[]
    for y in replacements:
        v=x.clone()
        if y is not None:v[:,1,...,:y.shape[-2],:]=y
        signals.append(v)
    mem=DynamicCache();b=len(signals)
    for i,layer in enumerate(torch.cat(signals,dim=2)):mem.update(layer[0],layer[1],i)
    r=net.model(input_ids=tx[:,n:].expand(b,-1),position_ids=pos[:,n:].expand(b,-1),
        attention_mask=m[:,:,n:,:].expand(b,-1,-1,-1),past_key_values=mem,
        cache_position=torch.arange(n,tx.shape[1]),use_cache=True)
    return net.lm_head(r.last_hidden_state[:,[u-n for u in end]])
def observe(net,tk,stem,bos,donors=None,reference=False):
    ids=[tk.encode(str(i),add_special_tokens=False)[0] for i in range(1,6)]
    assert ids==[16,17,18,19,20]
    low=initial(tk,bos);errs=[];hashes=[]
    start=time.monotonic();rec=[]
    for no,i in enumerate(INDEX):
        t,p,m,end,n,paths=inputs(tk,i,bos);assert t[0,:len(low)].tolist()==low
        hashes.append(hashlib.sha256((dg(t)+dg(p)+dg(m)).encode()).hexdigest())
        if donors is None:
            v=net.model(input_ids=t,position_ids=p,attention_mask=m,use_cache=reference)
            scores=net.lm_head(v.last_hidden_state[:,end])
            if reference:
                x=stack(v,n)
                torch.save((hashes[-1],x,scores[0,:,ids]),'tmp-'+stem+'-'+str(i)+'.pt')
                j=(no*5)%16
                plain=net(t[:,paths[end[j]]],use_cache=False,logits_to_keep=1).logits[0,-1,ids]
                errs.append(float(abs(plain-scores[0,j,ids]).max()))
                assert errs[-1]<.01
            outputs={stem:scores[0]}
        else:
            proof,x,orig=torch.load('tmp-'+stem+'-'+str(i)+'.pt',weights_only=True)
            assert proof==hashes[-1]
            names=list(donors);items=list(donors.values())
            check=no%4==0
            if check:items.append(None)
            scores=suffix(net,t,p,m,end,n,x,items,ids)
            if check:
                errs.append(float(abs(scores[-1,:,ids]-orig).max()))
                assert errs[-1]<.01
            outputs=dict(zip(names,scores))
        for tag,z in outputs.items():
            f=z[:,ids]
            rec.append([tag,i,f.tolist(),(f.logsumexp(1)-z.logsumexp(1)).exp().tolist(),z.argmax(1).tolist()])
        if no%4==3 or not no:print(stem,i,round(time.monotonic()-start,1),flush=True)
    return dict(stem=stem,keys=keys,bos=bos,shared=len(low),ids=ids,hashes=hashes,checks=errs,rows=rec)
def dump(f,obj):
    tmp=Path(f+'.part')
    tmp.write_text(json.dumps(obj,allow_nan=False,separators=(',',':')))
    tmp.replace(f)
def native(s):
    tk=tokenizer();net=model(s)
    for b in (0,1):
        tag=s+str(b)
        torch.save(states(net,tk,b),'common-'+tag+'.pt')
        dump('probe-'+tag+'.json',observe(net,tk,tag,b,reference=True))
def swap(s):
    tk=tokenizer();net=model(s)
    other='dpo' if s=='sft' else 'sft'
    for b in (0,1):
        tag=s+str(b)
        u=torch.load('common-'+other+str(b)+'.pt',weights_only=True)
        dump('switch-'+tag+'.json',observe(net,tk,tag,b,{'switch-'+tag:u}))
if __name__=='__main__':(native if sys.argv[1]=='native' else swap)(sys.argv[2])
