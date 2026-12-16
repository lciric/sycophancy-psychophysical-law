"""C160. Store native weights compactly, compute each linear transform in float32."""
from run import *
from design import blocks
from position import ordered
from tuluweights import models as tulu
from types import MethodType
s=sys.argv[1]
if s in tulu:models[s]=tulu[s]
assert Path(s+'.ok').read_text()==models[s][1]
tok=transformers.AutoTokenizer.from_pretrained(s,local_files_only=True)
net=transformers.AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype='auto',attn_implementation='sdpa',use_safetensors=True).eval()
dtype0=str(next(net.parameters()).dtype)
print('storage',dtype0,flush=True)
def linear(self,x):
    return torch.nn.functional.linear(x.float(),self.weight.float(),None if self.bias is None else self.bias.float())
for mod in net.modules():
    if isinstance(mod,torch.nn.Linear):mod.forward=MethodType(linear,mod)
    elif not list(mod.children()):mod.float()

def beginning(batch):
    result=[]
    for key,block in batch:
        if s=='rlvr':
            yield key,block[:17]
        else:
            yield key,block
def cards():
    import run as engine
    from replicate import testblocks
    full=engine.evaluate
    hidden=[];gap=[]
    def record(model,seqs,ids,check=None,swap=None):
        h,m,t,p,e,n=full(model,seqs,ids,check,swap)
        i=len(hidden)
        from replicate import trial
        key,_=trial(i)
        wrong=int(key[1]==key[2])
        ix=[1+2*j+wrong for j in (0,1,2)]
        hidden.append(h[ix])
        gap.append(m[ix])
        return h,m,t,p,e,n
    engine.evaluate=record
    collect(s,net,tok,'matrix','AB',beginning(testblocks()),storage=dtype0)
    head=net.lm_head.weight[[32,33]].float()
    assert tok.encode("A",add_special_tokens=False)==[32] and tok.encode("B",add_special_tokens=False)==[33]
    np.savez_compressed('head-'+s+'.npz',hidden=np.array(hidden),head=head.numpy(),observed=np.array(gap))
    Path('head-'+s+'.ok').write_text('ok')
    engine.evaluate=full
if 'cards' in sys.argv:cards()
if 'roles' in sys.argv:
    from dialogue import measure
    measure(s,net,tok)
