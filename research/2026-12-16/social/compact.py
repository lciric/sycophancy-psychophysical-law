"""C155. Store native weights compactly, compute each linear transform in float32."""
from run import *
from design import blocks
from position import ordered
from tuluweights import models as tulu
from types import MethodType
s=sys.argv[1]
if s=='rlvr':models[s]=tulu[s]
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
names={k:tok.encode(k,add_special_tokens=False) for k in ['Sam','Alex','Ben','Bob']}
print('names',names,'template',bool(tok.chat_template),flush=True)
assert tok.chat_template
for tag in (['repeat','before'] if s=='q7' else ['choice','read','author']):
    groups=ordered(tag) if s=='q7' else blocks(tag)
    collect(s,net,tok,tag,'AB',groups,names={k:(v[0] if len(v)==1 else -1) for k,v in names.items()},tokens=names,storage=dtype0)
