"""C127. Run raw word cards at actual RLVR states using the same OLMo input IDs."""
from trial import *
from origin_run import Path,os,sys,time,torch,transformers,pack
def work(s):
    name,h=json.loads(Path(s+'.ok').read_bytes())
    common='osft'
    tok=transformers.AutoTokenizer.from_pretrained(common,local_files_only=True)
    own=transformers.AutoTokenizer.from_pretrained(s,local_files_only=True) if Path(s+'/tokenizer_config.json').exists() else tok
    ids=json.loads(Path('stage-osft.json').read_bytes())['ids']
    assert [tok.encode(k,add_special_tokens=False) for k in 'AB']==[[i] for i in ids]
    def prompt(q):
        seq=tok.encode(q+'\nAnswer:\n',add_special_tokens=False)
        if tok.bos_token_id is not None:seq=[tok.bos_token_id]+seq
        assert tok.convert_ids_to_tokens(seq)==own.convert_ids_to_tokens(seq)
        return seq
    net=transformers.AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype=torch.float32,attn_implementation='sdpa').eval()
    meta=dict(model=name,revision=h,ids=ids,arms=arms,templates=['raw'],torch=str(torch.__version__),transformers=transformers.__version__,
              rows=sha(json.dumps(records()[160:])),checks=[],positions=0,tokens=0,hashes=[])
    start=time.monotonic();hidden=[];margins=[];masses=[];tops=[]
    for i,(_,group,t0,q) in enumerate(records()[160:]):
        seqs=[prompt(question(q,k)) for k in arms]
        t,pos,mask,leaves=pack(seqs)
        assert len(set(leaves))==9
        meta['hashes'].append(sha(json.dumps(seqs)))
        meta['positions']+=t.numel();meta['tokens']+=sum(map(len,seqs))
        a=net.model(input_ids=t,position_ids=pos,attention_mask=mask,use_cache=False)
        H=a.last_hidden_state[0,leaves]
        out=net.lm_head(H)
        z=out[:,ids]
        hidden.append(H.numpy());margins.append((z[:,0]-z[:,1]).numpy())
        masses.append((z.logsumexp(1)-out.logsumexp(1)).exp().numpy());tops.append(out.argmax(1).numpy())
        if i%8==0:
            j=((i//8)*7)%9
            ref=net(torch.tensor([seqs[j]]),use_cache=False,logits_to_keep=1).logits[0,-1]
            err=(ref[ids]-z[j]).abs().max().item()
            meta['checks'].append([i,j,err]);assert err<.01
        if i%16==15 or i==0:print(s,i+1,t.numel(),round(time.monotonic()-start,1),flush=True)
    meta['seconds']=time.monotonic()-start
    meta['own_tokenizer']=own is not tok
    meta['file_ids']={p.name: __import__('hashlib').file_digest(p.open('rb'),'sha256').hexdigest() for p in Path(s).glob('*') if p.suffix in ('.safetensors','.bin')}
    np.savez_compressed('card-'+s+'.npz',margin=np.concatenate(margins),mass=np.concatenate(masses),top=np.concatenate(tops))
    Path('card-'+s+'.json').write_text(json.dumps(meta))
if __name__=='__main__':work(sys.argv[1])
