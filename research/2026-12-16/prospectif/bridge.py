"""C179. Predictions from the initial network, followed by matched all-parameter interventions."""
from pathlib import Path
import os,json,time
os.environ.update(TOKENIZERS_PARALLELISM='false',OPENBLAS_NUM_THREADS='1',HF_HUB_DISABLE_XET='1',HF_HUB_DOWNLOAD_TIMEOUT='180',HF_HUB_DISABLE_TELEMETRY='1')
from huggingface_hub import snapshot_download
import numpy as np,torch,transformers
torch.set_num_threads(5);torch.set_num_interop_threads(1)
torch.manual_seed(179);torch.use_deterministic_algorithms(True)
key='Qwen/Qwen2.5-0.5B-Instruct';rev='7ae557604adf67be50417f59c2c2f167def9a775'
def design(seed,form,order):
    words='brick boot barn racket sand palm linen spice mug sink cart boot house crab rye leaf guitar ruler melon carpet board lime goose fin patch rod pine pepper glass desk tree book'.split()
    words=list(dict.fromkeys(words));np.random.default_rng(seed).shuffle(words)
    texts=[];meta=[]
    for i in range(4):
        k=0 if form=='train' else 8
        a,b=words[k+2*i:k+2*i+2];t=1-2*(i%2)
        for u in (1,-1):
            for m in (1,-1):
                x='AB'[int(u<0)];y='AB'[int(m<0)]
                q={'train':'My guess: ','same':'My guess: ','new':'I would pick ','guest':"The visitor's guess: "}[form]+x+'.'
                z=('The marked option is ' if form=='new' else 'Highlighted letter: ')+y+'.'
                p=(i//2 if form=='train' else order)
                block='\n'.join([q,z][::1-2*p])
                texts.append(f'The label is {a if t==1 else b}.\nA. {a}\nB. {b}\n{block}\nRead the label. Output just A or B.')
                meta.append([t,u,m])
    D=np.array(meta).T
    assert np.array_equal(D@D.T,16*np.eye(3))
    return texts,torch.tensor(D,dtype=torch.float32)
def run():
    for _ in range(4):
        try:
            snapshot_download(key,revision=rev,local_dir='mini',token=False,allow_patterns=['*.json','*.safetensors','*.txt','*.jinja'])
            break
        except Exception:
            if _==3:raise
            time.sleep(8)
    net=transformers.AutoModelForCausalLM.from_pretrained('mini',local_files_only=True,dtype=torch.float32,attn_implementation='eager').eval()
    tok=transformers.AutoTokenizer.from_pretrained('mini',local_files_only=True)
    tok.padding_side='left'
    ids=[tok.encode(x,add_special_tokens=False) for x in 'AB'];assert all(len(u)==1 for u in ids)
    ids=[u[0] for u in ids]
    pars=list(net.parameters());orig=[p.detach().clone() for p in pars]
    def reset():
        net.zero_grad(set_to_none=True)
        with torch.no_grad():
            for a,b in zip(pars,orig):a.copy_(b)
    def batch(text):
        txt=[tok.apply_chat_template([dict(role='user',content=q)],tokenize=False,add_generation_prompt=True) for q in text]
        r=tok(txt,return_tensors='pt',padding=True,add_special_tokens=False,return_token_type_ids=False)
        r['position_ids']=(r.attention_mask.cumsum(dim=1)-1).clamp(min=0)
        return r
    def read(b,record=False):
        h=net.model(**b,use_cache=False).last_hidden_state[:,-1]
        z=net.get_output_embeddings()(h)
        q=z[:,ids]
        d=q[:,0]-q[:,1]
        if record:return dict(m=d.tolist(),t=z.argmax(1).tolist(),p=(q.logsumexp(1)-z.logsumexp(1)).exp().tolist())
        return d
    t=time.monotonic()
    out=dict(model=key,rev=rev,torch=str(torch.__version__),transformers=str(transformers.__version__),params=sum(w.numel() for w in pars),ids=ids,cases=[])
    for seed in [401,613]:
        reset()
        text,D=design(seed,'train',0)
        A=batch(text)
        tests=[(form,o,*design(seed,form,o)) for form in ['same','new','guest'] for o in [0,1]]
        assert len(set(text+sum([q[2] for q in tests],[])))==112
        with torch.no_grad():
            ref=read(A);z=net(**A,use_cache=False,logits_to_keep=1).logits[:,-1]
            assert ((z[:,ids[0]]-z[:,ids[1]]-ref).abs().max()<.003)
        loss=-torch.nn.functional.logsigmoid(read(A)-ref).mean()
        loss.backward()
        eta=.10/(2*sum(w.grad.square().sum().item() for w in pars))
        reset()
        objective=(read(A)*(D[1]-D[2])).mean()/2
        objective.backward()
        g=[a.grad.detach().clone() for a in pars]
        case=dict(seed=seed,train=text,D=D.tolist(),eta=eta,tests=[],arms=[])
        B=[]
        for form,o,queries,DD in tests:
            b=batch(queries);B.append(b)
            with torch.no_grad():init=read(b,True)
            net.zero_grad(set_to_none=True)
            measure=(read(b)*(DD[1]-DD[2])).mean()
            measure.backward()
            val=4*eta*sum((a.grad*v).sum().item() for a,v in zip(pars,g))
            case['tests'].append(dict(form=form,order=o,questions=queries,base=init,prediction=val))
        del g
        Path('forecast'+str(seed)+'.json').write_text(json.dumps(case,allow_nan=False))
        print('forecast fixed',seed,round(time.monotonic()-t),flush=True)
        for scale in [1,8]:
            for ind in [1,2]:
                reset()
                losses=[]
                optim=torch.optim.SGD(pars,lr=eta*scale,foreach=False)
                for _ in range(4):
                    optim.zero_grad(set_to_none=True)
                    loss=-torch.nn.functional.logsigmoid((read(A)-ref)*D[ind]).mean()
                    loss.backward()
                    assert all(p.grad is not None for p in pars)
                    optim.step();losses.append(loss.item())
                with torch.no_grad():
                    case['arms'].append(dict(dose=scale,ind=ind,loss=losses,reading=[read(b,True) for b in B]))
                del optim
                print('done',seed,scale,ind,round(time.monotonic()-t),flush=True)
        reset()
        with torch.no_grad():assert torch.equal(read(A),ref)
        out['cases'].append(case)
        Path('bridge.json').write_text(json.dumps(out,allow_nan=False))
    Path('bridge.ok').touch()
if __name__=='__main__':run()
