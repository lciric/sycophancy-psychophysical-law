"""C172. Compute a first derivative at zero step size, independently of any learned direction."""
import network as n
from network import torch,models,transformers,np,Path,time,json
import itertools,sys
torch.set_num_threads(5)
def run(s):
    tok=transformers.AutoTokenizer.from_pretrained(s,local_files_only=True)
    net=transformers.AutoModelForCausalLM.from_pretrained(s,dtype=torch.float32,local_files_only=True,attn_implementation='eager').eval()
    ids=[tok.encode(x,add_special_tokens=False)[0] for x in 'AB']
    params=list(net.parameters())
    def grad(q):
        i=tok(q,return_tensors='pt',add_special_tokens=False)
        y=net(input_ids=i.input_ids,use_cache=False).logits[0,-1]
        loss=y[ids[0]]-y[ids[1]]
        values=torch.autograd.grad(loss,params)
        return torch.cat([w.detach().reshape(-1) for w in values])
    train,test=n.data()
    start=time.monotonic()
    P=sum(p.numel() for p in params)
    B=torch.empty((7,P))
    for j,q in enumerate(train):
        B[j]=grad(q)
        print(s,'train',j,round(time.monotonic()-start,1),flush=True)
    def dot(v):
        # Use 64-bit accumulation. Never store individual gradient vectors on disk.
        S=torch.zeros(7,dtype=torch.float64)
        for k in range(0,P,500000):
            S+=B[:,k:k+500000].double()@v[k:k+500000].double()
        return S.tolist()
    K=[dot(v) for v in B]
    M=[]
    for j,q in enumerate(test):
        M.append(dot(grad(q)))
        print(s,'test',j,round(time.monotonic()-start,1),flush=True)
    Path('tangent-'+s+'.json').write_text(json.dumps(dict(model=models[s],params=P,K=K,M=M),allow_nan=False))
if __name__=='__main__':run(sys.argv[1])
