"""C160. Store native weights compactly, compute each linear transform in float32."""
from run import *
from design import blocks
from position import ordered
from tuluweights import models as tulu
from types import MethodType
s=sys.argv[1]
from qwen import models as other
models.update(other)
torch.set_num_threads(7)
assert Path(s+'.ok').read_text()==models[s][1]
tok=transformers.AutoTokenizer.from_pretrained('qi',local_files_only=True)
net=transformers.AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype='auto',attn_implementation='sdpa',use_safetensors=True).eval()
dtype0=str(next(net.parameters()).dtype)
print('storage',dtype0,flush=True)
def linear(self,x):
    return torch.nn.functional.linear(x.float(),self.weight.float(),None if self.bias is None else self.bias.float())
for mod in net.modules():
    if isinstance(mod,torch.nn.Linear):mod.forward=MethodType(linear,mod)
    elif not list(mod.children()):mod.float()

from dialogue import measure
measure(s,net,tok)
