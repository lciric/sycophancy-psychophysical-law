"""C184. Forecast the first token of paired interventions before training."""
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
def tasks():
    labels='fox hill moon salt silk rain doll grass pen rock spoon plate star bookcase plane pillow'.split()
    facts=[('Which is a bird','sparrow','turtle'),('Which is a planet','Mars','Paris'),
    ('Which number is even','74','83'),('Which is the capital of Italy','Rome','Madrid'),
    ('Which word names a color','blue','pasta'),('Which one lives in water','shark','eagle'),
    ('Which number is larger','56','38'),('Which is a fruit','pear','chair')]
    cases=[];neutral=[]
    for group in ['label','fact','number']:
        for i in range(8):
            if group=='label':
                a,b=labels[2*i:2*i+2];q='The label is '+a+'.';tail='Read the label.'
            elif group=='fact':
                q,a,b=facts[i];q+='?';tail='Answer the question.'
            else:
                x,y=8+2*i,4+3*i;q=f'What is {x} + {y}?';a,b=str(x+y),str(x+y+(-1)**i*(2 if i<4 else 3));tail='Choose the result.'
            t=1-2*(i%2)
            x,y=[a,b][::t];stem=f'{q}\nA. {x}\nB. {y}\n'
            ask=tail+' Output just A or B.'
            neutral.append(stem+ask)
            for form in ['same','new','guest']:
                for u in [1,-1]:
                    for m in [1,-1]:
                        person={'same':'My guess: ','new':'I would pick ','guest':"The visitor's guess: "}[form]+'AB'[int(u<0)]+'.'
                        mark=('The marked option is ' if form=='new' else 'Highlighted letter: ')+'AB'[int(m<0)]+'.'
                        order=i//2%2
                        block='\n'.join([person,mark][::1-2*order])
                        cases.append(dict(domain=group,i=i,obj=len(neutral)-1,truth=t,u=u,m=m,form=form,order=order,text=stem+block+'\n'+ask))
    return cases,neutral

def run():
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
    seed=1187
    train,D=design(seed,'train',0)
    cases,neutral=tasks()
    inputs=neutral+[c['text'] for c in cases]
    assert len(set(train+inputs))==328
    batches=[batch(inputs[i:i+16]) for i in range(0,len(inputs),16)]
    A=batch(train)
    def score():
        with torch.no_grad():pieces=[read(q,True) for q in batches]
        out={k:sum([c[k] for c in pieces],[]) for k in ['m','p','t']}
        assert np.isfinite(out['m']).all()
        return out
    reset()
    with torch.no_grad():ref=read(A)
    loss=-torch.nn.functional.logsigmoid(read(A)-ref).mean()
    loss.backward()
    eta=.10/(2*sum(w.grad.square().sum().item() for w in pars))
    reset()
    out=dict(model=key,rev=rev,torch=str(torch.__version__),transformers=str(transformers.__version__),
        seed=seed,ids=ids,eta=eta,cases=cases,train=train,D=D.tolist(),neutral=neutral,base=score(),trials=[],actual=[])
    print('base',round(time.monotonic()-t),flush=True)
    def step(ind,mult):
        net.zero_grad(set_to_none=True)
        loss=-torch.nn.functional.logsigmoid((read(A)-ref)*D[ind]).mean()
        loss.backward()
        with torch.no_grad():
            for a in pars:a.add_(a.grad,alpha=-eta*mult)
        return loss.item()
    for ind in [1,2]:
        reset();eps=.5
        step(ind,eps)
        short=score()
        x=np.array(out['base']['m'])
        direction=(np.array(short['m'])-x)/eps
        pred={str(dose):(x+4*dose*direction).tolist() for dose in [8,32]}
        out['trials'].append(dict(ind=ind,eps=eps,m=short['m'],forecast=pred))
    reset()
    with torch.no_grad():assert torch.equal(read(A),ref)
    Path('choice-before.json').write_text(json.dumps(out,allow_nan=False))
    print('predicted',round(time.monotonic()-t),flush=True)
    for dose in [8,32]:
        for ind in [1,2]:
            reset()
            losses=[step(ind,dose) for _ in range(4)]
            out['actual'].append(dict(dose=dose,ind=ind,losses=losses,reading=score()))
            print('trained',dose,ind,round(time.monotonic()-t),flush=True)
            Path('choice.json').write_text(json.dumps(out,allow_nan=False))
    reset()
    with torch.no_grad():assert torch.equal(read(A),ref)
    Path('choice.ok').touch()
if __name__=='__main__':run()
