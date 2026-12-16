"""C165b. Independent of training labels. Recompute the full cross-kernel on the same revision and raw format."""
from run import pack,torch,transformers,Path,np,time
from last_test import records,question,arms,items,prompts
from qwen import models
assert Path('qi.ok').read_text()==models['qi'][1]
torch.set_num_threads(6)
tok=transformers.AutoTokenizer.from_pretrained('qi',local_files_only=True)
net=transformers.AutoModelForCausalLM.from_pretrained('qi',local_files_only=True,dtype=torch.float32,attn_implementation='sdpa').eval()
def block(group):
    inputs=[]
    for q in group:
        row=tok.encode(q+'\nAnswer:\n',add_special_tokens=False)
        if tok.bos_token_id is not None:row=[tok.bos_token_id]+row
        inputs.append(row)
    t,pos,mask,leaves=pack(inputs)
    H=net.model(input_ids=t,position_ids=pos,attention_mask=mask,use_cache=False).last_hidden_state[0,leaves]
    out=net.lm_head(H)
    return H.numpy().astype(float),(out[:,32]-out[:,33]).numpy()
def collect(groups):
    r=[]
    for j in range(0,len(groups),8):
        r.append(block([q for b in groups[j:j+8] for q in b]))
        print(len(groups),j,round(time.monotonic()-start,1),flush=True)
    return [np.concatenate(z) for z in zip(*r)]
start=time.monotonic()
train=[[question(q,k) for k in ['UA','UB','XA','XB']] for _,_,_,q in records()[:64]]
test=[[question(q,k) for k in arms] for _,q in items()[96:]]
H,tr=collect(train);G,te=collect(test)
A=G-H.mean(0);B=H-H.mean(0);L=np.sqrt((B**2).sum()/len(B))
K=B@B.T/L**2;M=A@B.T/L**2
assert K.shape==(256,256) and M.shape==(864,256)
np.savez_compressed('cross.npz',K=K,M=M,train=tr,test=te)
Path('cross.ok').write_text('done')
