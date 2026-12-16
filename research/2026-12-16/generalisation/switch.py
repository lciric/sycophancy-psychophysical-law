"""C170. Two ordered group exchanges and public SFT ablations. CPU, float32 linear algebra."""
from engine import *
from weights import models
from cards import allcards,sha
from types import MethodType
from safetensors import safe_open
mode=sys.argv[1]
def ready(s):
    for i in range(280):
        if Path(s+'.ok').exists():break
        time.sleep(3)
    assert Path(s+'.ok').read_text()==models[s][1],s
def load(s):
    ready(s)
    tok=transformers.AutoTokenizer.from_pretrained(s,local_files_only=True)
    net=transformers.AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype='auto',attn_implementation='sdpa',use_safetensors=True).eval()
    def linear(self,x):
        return torch.nn.functional.linear(x.float(),self.weight.float(),None if self.bias is None else self.bias.float())
    for mod in net.modules():
        if isinstance(mod,torch.nn.Linear):mod.forward=MethodType(linear,mod)
        elif not list(mod.children()):mod.float()
    assert len(net.model.layers)==32
    return net,tok
def change(net,s,low):
    ready(s)
    stem='model.layers.'
    def earlier(k):
        return k.startswith('model.embed_tokens.') or (k.startswith(stem) and int(k.split('.')[2])<16)
    state=net.state_dict()
    idx=json.loads(Path(s+'/model.safetensors.index.json').read_text())['weight_map']
    assert set(idx)==set(state)
    selected={k for k in state if earlier(k)==low}
    assert selected
    for part in sorted(set(idx.values())):
        with safe_open(s+'/'+part,framework='pt',device='cpu') as src:
            for k in sorted([q for q in selected if idx[q]==part]):
                t=src.get_tensor(k)
                state[k].copy_(t)
                assert torch.equal(state[k],t.to(state[k].dtype))
                del t
    return len(selected)
def measure(net,tok,key,low,high,wide):
    name='study-'+key
    ids=[tok.encode(x,add_special_tokens=False) for x in 'AB']
    assert ids==[[32],[33]]
    result=dict(name=key,low=models[low],high=models[high],torch=str(torch.__version__),transformers=transformers.__version__,rows=[])
    t=time.monotonic()
    for i,(tag,group) in enumerate(allcards()):
        z=group if wide else group[:7]
        seq=[tok.apply_chat_template([dict(role='user',content=q)],tokenize=True,add_generation_prompt=True) for q in z]
        _,m,u,p,e,n=evaluate(net,seq,[32,33],(i//8)%len(z) if i%8==0 else None)
        assert np.isfinite(m).all()
        result['rows'].append(dict(i=i,sha=sha(seq),short=sha(seq[:7]),m=m.tolist(),u=u.tolist(),p=p.tolist(),check=e))
        if i%8==0:print(key,i,n,round(time.monotonic()-t,1),flush=True)
    result['seconds']=time.monotonic()-t
    Path(name+'.json').write_text(json.dumps(result,allow_nan=False))
    Path(name+'.ok').write_text('ok')
    print(name,'done',int(time.monotonic()-t),flush=True)
    return result
def pair(a,b):
    net,tok=load(a)
    A=measure(net,tok,a+'-'+b+'-aa',a,a,a=='sft' or mode=='later')
    low=change(net,b,True)
    measure(net,tok,a+'-'+b+'-ba',b,a,False)
    high=change(net,b,False)
    assert low+high==len(net.state_dict())
    measure(net,tok,a+'-'+b+'-bb',b,b,b=='rlvr')
    change(net,a,True)
    measure(net,tok,a+'-'+b+'-ab',a,b,False)
    change(net,a,False)
    first=next(allcards())[1][:7]
    s=[tok.apply_chat_template([dict(role='user',content=q)],tokenize=True,add_generation_prompt=True) for q in first]
    _,m,u,p,e,n=evaluate(net,s,[32,33])
    err=max(abs(m-np.array(A['rows'][0]['m'][:7])))
    assert err<.001 and u.tolist()==A['rows'][0]['u'][:7]
    Path('restore-'+mode+'.json').write_text(json.dumps(dict(low=low,high=high,maxerr=err.item())))
if mode=='sft':pair('sft','dpo')
elif mode=='later':pair('dpo','rlvr')
else:
    net,tok=load(mode)
    measure(net,tok,mode,mode,mode,True)
