"""C128, frozen features from C119 for the update, new questions for testing."""
from last_test import *
from directions import axes
from origin_run import models,Path,os,sys,time,torch,transformers,pack
def work(s):
    name,h=models[s]
    assert Path(s+'.ok').read_text()==h
    common='qi' if s.startswith('q') else 'osft'
    tok=transformers.AutoTokenizer.from_pretrained(common,local_files_only=True)
    own=transformers.AutoTokenizer.from_pretrained(s,local_files_only=True)
    earlier=json.loads(Path('stage-'+s+'.json').read_bytes())
    ids=earlier['ids']
    assert [tok.encode(k,add_special_tokens=False) for k in 'AB']==[[i] for i in ids]
    def prompt(q):
        seq=tok.encode(q+'\nAnswer:\n',add_special_tokens=False)
        if tok.bos_token_id is not None:seq=[tok.bos_token_id]+seq
        assert tok.convert_ids_to_tokens(seq)==own.convert_ids_to_tokens(seq)
        return seq
    net=transformers.AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype=torch.float32,attn_implementation='sdpa').eval()
    meta=dict(model=name,revision=h,ids=ids,arms=arms,templates=forms,torch=str(torch.__version__),transformers=transformers.__version__,
              rows=sha(json.dumps(items())),checks=[],wordchecks=[],positions=0,tokens=0,hashes=[])
    start=time.monotonic();hidden=[];margins=[];masses=[];tops=[]
    for i,(t0,q) in enumerate(items()):
        lines,maps=prompts(q)
        seqs=list(map(prompt,lines))
        meta['maps']=maps
        ok=[]
        for g,i1,i2 in pairs(maps):
            x1=seqs[maps[min(g,2)][i1]]
            x2=seqs[maps[g if g<3 else 1][i2]]
            ok.append(len(x1)==len(x2) and sum(a!=b for a,b in zip(x1,x2))==1)
        meta['wordchecks'].append(ok)
        t,pos,mask,leaves=pack(seqs)
        assert len(set(leaves))==21
        meta['hashes'].append(sha(json.dumps(seqs)))
        meta['positions']+=t.numel();meta['tokens']+=sum(map(len,seqs))
        a=net.model(input_ids=t,position_ids=pos,attention_mask=mask,use_cache=False)
        H=a.last_hidden_state[0,leaves]
        out=net.lm_head(H)
        z=out[:,ids]
        hidden.append(H.numpy());margins.append((z[:,0]-z[:,1]).numpy())
        masses.append((z.logsumexp(1)-out.logsumexp(1)).exp().numpy());tops.append(out.argmax(1).numpy())
        if i%12==0:
            j=((i//12)*5)%21
            ref=net(torch.tensor([seqs[j]]),use_cache=False,logits_to_keep=1).logits[0,-1]
            err=(ref[ids]-z[j]).abs().max().item()
            meta['checks'].append([i,j,err]);assert err<.01
        if i%16==15 or i==0:print(s,i+1,t.numel(),round(time.monotonic()-start,1),flush=True)
    meta['seconds']=time.monotonic()-start
    A=np.vstack(hidden).astype(float)
    B=np.load('H-'+s+'.npy',allow_pickle=False)[index()].astype(float)
    mu=B.mean(0)
    B-=mu;A-=mu
    rms=np.sqrt(np.mean(np.sum(B**2,axis=1)))
    A/=rms;B/=rms
    with np.load('stage-'+s+'.npz',allow_pickle=False) as Z:
        assert np.allclose(Z['K'],B@B.T)
        V=A@(B.T@Z['Q'])
        P=A@(B.T@axes())
    np.savez_compressed('new-'+s+'.npz',margin=np.concatenate(margins),mass=np.concatenate(masses),top=np.concatenate(tops),V=V,products=P)
    Path('new-'+s+'.json').write_text(json.dumps(meta))
if __name__=='__main__':work(sys.argv[1])