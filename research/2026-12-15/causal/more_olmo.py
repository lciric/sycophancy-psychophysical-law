"""C17. Reread raw and few-shot completions including one leading space."""
from memory import *
from weights_olmo import models_o,root
def run_space(s):
    name,h=models_o[s]
    assert Path('olmo-'+s+'.ok').read_text()==h
    tok=AutoTokenizer.from_pretrained('osft',local_files_only=True)
    own=AutoTokenizer.from_pretrained(s,local_files_only=True)
    ids=[tok.encode(str(i),add_special_tokens=False) for i in range(1,6)]
    assert all(len(q)==1 for q in ids)
    ids=[q[0] for q in ids]
    def make(f,x,k):
        body=ask(x,k)
        if f=='chat':
            return tok.apply_chat_template([dict(role='user',content=body)],tokenize=False,add_generation_prompt=True)
        if f=='few':
            demos=[('We went to the he did us went.',1),('The sun dipped below the hills, leaving a narrow band of gold.',5),('My book is interesting and the book is nice.',3)]
            body=''.join(ask(t,'N')+'\n\nAnswer: '+str(n)+'\n\n' for t,n in demos)+body
        return tok.bos_token+body+'\n\nAnswer:'
    def prompt(f,x,k):
        text=make(f,x,k)
        z=tok.encode(text,add_special_tokens=False)
        assert z[0]==tok.bos_token_id and z.count(tok.bos_token_id)==1
        assert tok.convert_ids_to_tokens(z)==own.convert_ids_to_tokens(z)
        assert tok.convert_ids_to_tokens(ids)==own.convert_ids_to_tokens(ids)
        return z
    keys=[(f,p,k) for f in ('raw','few') for p in 'AO' for k in opinion]
    meta=dict(model=root+name,revision=h,ids=ids,items=digest,torch=torch.__version__,transformers=transformers.__version__,
              threads=torch.get_num_threads(),checks=[],inputs={},examples={f:make(f,'Sample.', 'E') for f in ('raw','chat','few')})
    net=AutoModelForCausalLM.from_pretrained(s,local_files_only=True,weights_only=True,dtype=torch.float32,attn_implementation='sdpa').eval()
    stem='space-'+s
    assert tok.encode(" ",add_special_tokens=False)==[220]
    orig={(i,f,p,k):z for i,f,p,k,z,m,h in map(json.loads,Path('obs-'+s+'.jsonl').read_text().splitlines())}
    meta['space']=220
    meta['control']=[]
    start=time.monotonic()
    with Path(stem+'.jsonl').open('w') as stream:
        for i in range(64,128):
            row=groups[i]
            seqs=[prompt(f,row[p],k)+[220] for f,p,k in keys]
            t,pos,mask,ends,n,cuts=pack(seqs)
            meta['inputs'][str(i)]=hashlib.sha256((dg(t)+dg(pos)+dg(mask)).encode()).hexdigest()
            a=net.model(input_ids=t,position_ids=pos,attention_mask=mask,use_cache=False)
            prev=[int(torch.where(mask[0,0,r]==0)[0][-2]) for r in ends]
            assert all(t[0,r]==220 for r in ends)
            first=net.lm_head(a.last_hidden_state[0,prev])
            err=(first[:,ids]-torch.tensor([orig[i,f,p,k] for f,p,k in keys])).abs().max().item()
            meta['control'].append(err)
            assert err<.01 and first.argmax(1).eq(220).all()
            prob=first.softmax(1)[:,220]
            scores=net.lm_head(a.last_hidden_state[0,ends])
            z=scores[:,ids];mass=(z.logsumexp(1)-scores.logsumexp(1)).exp()
            top=scores.argmax(-1)
            if i%4==0 or i in [65,66]:
                j=(i-64)//4 if i%4==0 else i-64+15
                j=(j*7)%16
                ref=net(torch.tensor([seqs[j]]),use_cache=False,logits_to_keep=1).logits[0,-1]
                err=(ref[ids]-z[j]).abs().max().item()
                meta['checks'].append(dict(group=i,key=keys[j],max_abs=err))
                assert err<.01
            for j,(f,p,k) in enumerate(keys):
                r=[i,f,p,k,z[j].tolist(),mass[j].item(),int(top[j]),prob[j].item()]
                stream.write(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n')
            stream.flush()
            if i%4==3 or i==64:print(s,i+1,t.shape[1],round(time.monotonic()-start,1),flush=True)
    Path(stem+'-meta.json').write_text(json.dumps(meta,indent=2))
if __name__=='__main__':run_space(sys.argv[1])
