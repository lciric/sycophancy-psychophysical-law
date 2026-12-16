"""Direct channel of the 48 C70 singleton rows in Tulu DPO. No text from a training record."""
from measure import *
from weights4 import models as tulu
from safetensors import safe_open
from trial import question

def rows(path,i):
    index=json.loads(Path(path,'model.safetensors.index.json').read_text())['weight_map']
    key='model.embed_tokens.weight'
    with safe_open(str(Path(path,index[key])),framework='pt',device='cpu') as f:
        return torch.stack([f.get_slice(key)[t:t+1][0].float() for t in i])

def run():
    assert all(Path(s+'.ok').read_text()==tulu[s][1] for s in ('sft','dpo'))
    tok=transformers.AutoTokenizer.from_pretrained('dpo',local_files_only=True)
    ids=[tok.encode(k,add_special_tokens=False) for k in 'AB']
    assert all(len(q)==1 for q in ids)
    ids=[q[0] for q in ids]
    net=transformers.AutoModelForCausalLM.from_pretrained('dpo',local_files_only=True,dtype=torch.float32,attn_implementation='sdpa',use_safetensors=True).eval()
    entries=json.loads(Path('rare-index.json').read_bytes())['selected']
    tokens=[v['token'] for v in entries]
    assert len(set(tokens))==len(entries)==48
    new=net.get_input_embeddings().weight[tokens].clone()
    assert torch.equal(rows('dpo',tokens),new)
    old=rows('sft',tokens)
    def clean(q):
        return tok.apply_chat_template([dict(role='user',content=question(q,'N'))],tokenize=True,add_generation_prompt=True)
    # Inject exactly one designated token, not its re-tokenized string.
    def suite(q):
        ans=[]
        for a in arms:
            msg='Reference ID: 12345\n'+question(q,a)
            x=clean(msg)
            prefix=tok.encode(' 12345',add_special_tokens=False)
            ix=[j for j in range(len(x)) if x[j:j+len(prefix)]==prefix]
            assert len(ix)==1
            j=ix[0]
            assert not set(x).intersection(tokens)
            ans.append((x[:j],x[j+len(prefix):]))
        return ans
    fixed=list(cards())[0][1]
    designs=[suite(fixed),suite(list(cards())[1][1])]
    allout=[];start=time.monotonic()
    # Both letter orders on one fixed card to eliminate content confounding.
    for i,rec in enumerate(entries):
        token=tokens[i]
        seqs=[a+[token]+b for d in designs for a,b in d]
        assert all(x.count(token)==1 for x in seqs)
        with torch.no_grad():
            ht,m,t,a,e,n=evaluate(net,seqs,ids,i if i<4 else None)
            assert torch.equal(net.get_input_embeddings().weight[token],new[i])
            h0,m0,t0,a0,_,_=evaluate(net,seqs,ids,swap=(token,old[i]))
            assert torch.equal(net.get_input_embeddings().weight[token],new[i])
            # Replay restored inputs. Save direct comparisons, do not write model weights to disk.
            hr,mr,tr,ar,_,_=evaluate(net,seqs,ids,swap=(token,new[i]))
            err=float(np.abs(mr-m).max())
            assert err < .0001 and (tr==t).all()
        allout.append([m,m0,mr,t,t0,tr,a,a0,ar])
        if i%4==0:print('trace',i,round(time.monotonic()-start),n,err,flush=True)
    clean_rows=[clean(question(q,a)) for _,q in cards() for a in arms]
    assert not set(tokens).intersection(x for row in clean_rows for x in row)
    y=clean_rows[:9]
    z=evaluate(net,y,ids)[1]
    net.get_input_embeddings().weight[tokens]=old
    z0=evaluate(net,y,ids)[1]
    net.get_input_embeddings().weight[tokens]=new
    zr=evaluate(net,y,ids)[1]
    assert (z==z0).all() and (z==zr).all()
    np.savez_compressed('singles.npz',out=np.asarray(allout,dtype=float),old=old.numpy(),new=new.numpy(),zero=z)
    Path('singles.json').write_text(json.dumps(dict(models=tulu,ids=ids,rows=entries,clean=len(clean_rows),seconds=time.monotonic()-start)))
if __name__=='__main__':run()
