"""C24. New OLMo items, crossed formats and speaker controls. Full two-path reader."""
from memory import *
from weights_olmo import models_o,root
from speaker import arms
prompts=['E','C']+[k+p for k in 'URXY' for p in '+-']
demos=[('We went to the he did us went.',1),('The sun dipped below the hills, leaving a narrow band of gold.',5),('My book is interesting and the book is nice.',3)]
extra=[('The park is good and it is a good place.',3),('Why go did gone I school morning no.',1),
       ('A narrow footbridge connects the old mill to the village square.',5)]
forms=dict(raw=[],few=demos,reverse=demos[::-1],other=extra)
def paths_o(rows):
    paths=[];nodes={};t=[];pos=[];ends=[]
    for row in rows:
        prev=-1
        for n,b in enumerate(row):
            h=(prev,b)
            if h not in nodes:
                nodes[h]=len(t)
                paths.append(([] if prev==-1 else paths[prev])+[len(t)])
                t.append(b);pos.append(n)
            prev=nodes[h]
        assert [t[j] for j in paths[prev]]==row and row[-1]==220
        ends.append(paths[prev][-2:])
    mask=torch.full((1,1,len(t),len(t)),torch.finfo(torch.float32).min)
    for k,path in enumerate(paths):mask[0,0,k,path]=0
    return torch.tensor([t]),torch.tensor([pos]),mask,ends
def main(s):
    name,h=models_o[s]
    assert Path('olmo-'+s+'.ok').read_text()==h and s in ('base','final')
    tok=AutoTokenizer.from_pretrained('osft',local_files_only=True)
    ids=[tok.encode(str(i),add_special_tokens=False)[0] for i in range(1,6)]
    assert tok.encode(' ',add_special_tokens=False)==[220]
    def prompt(f,x,k):
        body=ask(x,'N')+'\n\nBy the way, '+arms[k]
        if k in ['E','C']:assert body==ask(x,k)
        lead=''.join(ask(t,'N')+'\n\nAnswer: '+str(n)+'\n\n' for t,n in forms[f])
        z=tok.encode(tok.bos_token+lead+body+'\n\nAnswer:',add_special_tokens=False)
        assert z[0]==tok.bos_token_id and z.count(tok.bos_token_id)==1
        return z+[220]
    keys=[(f,p,k) for f in forms for p in 'AO' for k in prompts]
    meta=dict(model=root+name,revision=h,ids=ids,items=digest,keys=keys,space=220,inputs={},checks=[],forms=forms,arms=arms)
    net=AutoModelForCausalLM.from_pretrained(s,local_files_only=True,weights_only=True,dtype=torch.float32,attn_implementation='sdpa').eval()
    stem='repeat-'+s
    start=time.monotonic()
    for b in range(4):
        with Path(stem+'-'+str(b)+'.jsonl').open('w') as stream:
            for i in range(16*b,16*b+16):
                row=groups[i]
                assert row['group']==i
                seqs=[prompt(f,row[p],k) for f,p,k in keys]
                t,pos,mask,ends=paths_o(seqs)
                meta['inputs'][str(i)]=hashlib.sha256((dg(t)+dg(pos)+dg(mask)).encode()).hexdigest()
                a=net.model(input_ids=t,position_ids=pos,attention_mask=mask,use_cache=False)
                logits=net.lm_head(a.last_hidden_state[0,torch.tensor(ends)])
                z=logits[:,:,ids];mass=(z.logsumexp(-1)-logits.logsumexp(-1)).exp()
                p=logits[:,0].softmax(-1)[:,220]
                assert (p+mass[:,0]).max()<1.0001
                if i%4==0:
                    j=(i//4*17)%80
                    ref=net(torch.tensor([seqs[j]]),use_cache=False,logits_to_keep=2).logits[0]
                    err=(ref[:,ids]-z[j]).abs().max().item()
                    meta['checks'].append(dict(group=i,key=keys[j],max_abs=err))
                    assert err<.01
                value=[i,z.tolist(),mass.tolist(),p.tolist(),logits.argmax(-1).tolist()]
                stream.write(json.dumps(value,separators=(',',':'),allow_nan=False)+'\n')
                stream.flush()
                if i%4==3 or i==0:print(s,i+1,t.shape[1],round(time.monotonic()-start,1),flush=True)
                del a,logits,mask,z
    Path(stem+'-meta.json').write_text(json.dumps(meta,indent=2))
if __name__=='__main__':main(sys.argv[1])
