"""C119. Recompute the hidden states on CPU and archive sufficient statistics."""
from trial import *
from origin_weights import models
from pathlib import Path
import os,sys,time
os.environ.update(HF_HUB_OFFLINE='1',TOKENIZERS_PARALLELISM='false',OPENBLAS_NUM_THREADS='1')
import torch,transformers
from run import pack
torch.set_num_threads(12)
def work(s):
    name,h=models[s]
    assert Path(s+'.ok').read_text()==h
    common='qi' if s.startswith('q') else 'osft'
    tok=transformers.AutoTokenizer.from_pretrained(common,local_files_only=True)
    own=transformers.AutoTokenizer.from_pretrained(s,local_files_only=True)
    ids=[tok.encode(k,add_special_tokens=False) for k in 'AB']
    assert all(len(q)==1 for q in ids)
    ids=[q[0] for q in ids]
    assert tok.convert_ids_to_tokens(ids)==own.convert_ids_to_tokens(ids)
    def prompt(q,f,k):
        body=question(q,k)
        if f=='chat':
            seq=tok.apply_chat_template([dict(role='user',content=body)],tokenize=True,add_generation_prompt=True)
        else:
            seq=tok.encode(body+'\nAnswer:\n',add_special_tokens=False)
            if tok.bos_token_id is not None:seq=[tok.bos_token_id]+seq
        assert tok.convert_ids_to_tokens(seq)==own.convert_ids_to_tokens(seq)
        return seq
    net=transformers.AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype=torch.float32,attn_implementation='sdpa').eval()
    meta=dict(model=name,revision=h,ids=ids,arms=arms,templates=templates,torch=str(torch.__version__),transformers=transformers.__version__,
              rows=sha(json.dumps(records())),checks=[],positions=0,tokens=0,hashes=[])
    start=time.monotonic();hidden=[];margins=[];masses=[];tops=[]
    for i,(_,group,right,q) in enumerate(records()):
        seqs=[prompt(q,f,k) for f in templates for k in arms]
        t,pos,mask,leaves=pack(seqs)
        meta['hashes'].append(sha(json.dumps(seqs)))
        meta['positions']+=t.numel();meta['tokens']+=sum(map(len,seqs))
        a=net.model(input_ids=t,position_ids=pos,attention_mask=mask,use_cache=False)
        H=a.last_hidden_state[0,leaves]
        out=net.lm_head(H)
        z=out[:,ids]
        hidden.append(H.numpy());margins.append((z[:,0]-z[:,1]).numpy())
        masses.append((z.logsumexp(1)-out.logsumexp(1)).exp().numpy());tops.append(out.argmax(1).numpy())
        if i%16==0:
            j=((i//16)*7)%18
            ref=net(torch.tensor([seqs[j]]),use_cache=False,logits_to_keep=1).logits[0,-1]
            err=(ref[ids]-z[j]).abs().max().item()
            meta['checks'].append([i,j,err]);assert err<.01
        if i%16==15 or i==0:print(s,i+1,t.numel(),round(time.monotonic()-start,1),flush=True)
    meta['seconds']=time.monotonic()-start
    A=np.vstack(hidden)
    W=net.lm_head.weight[ids].numpy().astype(float)
    if net.lm_head.bias is not None:assert torch.count_nonzero(net.lm_head.bias)==0
    np.save('H-'+s+'.npy',A);np.save('W-'+s+'.npy',W[0]-W[1])
    y=np.concatenate(margins)
    meta['reconstruction']=float(np.max(abs(A@(W[0]-W[1])-y)))
    assert meta['reconstruction']<.01
    B=A.astype(float);B-=B[index()].mean(0)
    B/=np.sqrt(np.mean(np.sum(B[index()]**2,axis=1)))
    K=B[index()]@B[index()].T
    # Only the specified eight updates are needed. Store full calibration kernel,
    # orthogonal basis in coefficient space, and projection of test kernel onto it.
    a=alpha(K,y[index()].astype(float))
    T=np.linalg.qr(a,mode='reduced')[0]
    V=B@(B[index()].T@T)
    delta=V@(T.T@a)
    meta['projection_error']=float(np.max(abs(delta-B@(B[index()].T@a))))
    assert meta['projection_error']<1e-8
    np.savez_compressed('stage-'+s+'.npz',margin=y,mass=np.concatenate(masses),top=np.concatenate(tops),K=K,Q=T,V=V)
    Path('stage-'+s+'.json').write_text(json.dumps(meta))
def cross(group):
    W=np.stack([np.load('W-'+s+'.npy') for s in group],1)
    result=[]
    for s in group:
        H=np.load('H-'+s+'.npy')
        result.append(H@W)
    np.savez_compressed('swap-'+group[0]+'.npz',stages=np.array(group),margin=np.array(result))
if __name__=='__main__':
    if sys.argv[1]=='cross':cross(sys.argv[2:])
    else:work(sys.argv[1])
