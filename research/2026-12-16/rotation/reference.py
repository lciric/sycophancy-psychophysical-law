"""Environment match for the original CPU code. Separate timeline measurements, no generation."""
import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',USE_TF='0',USE_FLAX='0')
import json,sys,hashlib
from pathlib import Path
import numpy as np
from trio import D,archive,SHA,REV
import torch,transformers
from safetensors.torch import load_file
torch.set_num_threads(1);torch.set_num_interop_threads(1)
torch.manual_seed(176);torch.use_deterministic_algorithms(True)
assert torch.__version__.split('+')[0]=='2.8.0' and transformers.__version__=='4.57.6'
p=Path(os.environ['PYTHIA_WEIGHTS'])
assert hashlib.sha256(p.read_bytes()).hexdigest()==SHA
config=json.loads((D/'config.json').read_text('utf8'))
assert config['model_type']=='gpt_neox'
conf=transformers.GPTNeoXConfig(**config)
net=transformers.GPTNeoXForCausalLM._from_config(conf,attn_implementation='eager',dtype=torch.float32)
net.load_state_dict(load_file(str(p)),strict=True);net.eval()
pars=list(net.parameters());orig=[x.detach().clone() for x in pars]
assert sum(x.numel() for x in pars)==14067712
t,P,ids=archive();eta=t['lr']
T=torch.tensor(t['train_ids'])
A=dict(input_ids=T,attention_mask=(T!=0).long(),position_ids=((T!=0).long().cumsum(1)-1).clamp(min=0))
ix=np.arange(7)
def read(sub=True):
    a={k:v[ix] for k,v in A.items()} if sub else A
    h=net.base_model(**a,use_cache=False).last_hidden_state[:,-1,:]
    z=net.get_output_embeddings()(h)[:,ids]
    return z[:,0]-z[:,1]
def reset():
    net.zero_grad(set_to_none=True)
    with torch.no_grad():
        for a,b in zip(pars,orig):a.copy_(b)
with torch.no_grad():base=read(False)
err=float(np.max(abs(base.numpy()-t['initial'])))
print('original stack',base,'error',err,flush=True)
def trajectory(i,rate,k):
    reset();z=torch.tensor(P[i]['sign'],dtype=torch.float32)
    opt=torch.optim.SGD(pars,lr=rate*eta,foreach=False)
    y=[];errors=[]
    for j in range(k):
        opt.zero_grad(set_to_none=True)
        a=read()
        y.append(a.detach().tolist())
        loss=-torch.nn.functional.logsigmoid((a-base)*z).mean()
        errors.append(loss.item());loss.backward();opt.step()
    with torch.no_grad():y.append(read(False).tolist())
    return y,errors
out=dict(torch=str(torch.__version__),transformers=str(transformers.__version__),threads=torch.get_num_threads(),revision=REV,initial_error=err,initial=base.tolist(),trials=[])
for rate,k in [(1,4),(4,1),(.25,16)]:
    curves=[];loss=[];I=[48,52,120]
    for i in I:
        y,e=trajectory(i,rate,k)
        curves.append(y);loss.append(e)
    C=np.array([P[i]['sign'] for i in I]);C=np.roll(C,-1,axis=0)-C
    gain=(np.array(curves)*C[:,None,:]).sum(axis=(0,2))
    rec=dict(rate=rate,steps=k,paths=curves,gains=gain.tolist(),loss=loss)
    if rate==1:
        rec['maxerror']=float(np.max(np.abs(np.array(curves)[:,-1]-np.array([P[i]['train']['m'] for i in I]))))
        rec['maxloss']=float(np.max(np.abs(np.array(loss)-np.array([P[i]['loss'] for i in I]))))
        print('final error',rec['maxerror'],'loss',rec['maxloss'],flush=True)
    out['trials'].append(rec);print(rate,gain,flush=True)
    (D/'torch.json').write_text(json.dumps(out,indent=2)+'\n','utf8')
out['passed']=err<.001 and out['trials'][0]['maxerror']<.01
(D/'torch.json').write_text(json.dumps(out,indent=2)+'\n','utf8')
print('Predeclared thresholds',out['passed'])
