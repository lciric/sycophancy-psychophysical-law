"""C78. Recompute the first 43 value vectors for each layer, after parameter swaps."""
from probe import *
from fingerprint import load
from collections import Counter
import itertools
def group(k):
    if k=='model.embed_tokens.weight':return 1
    if k in ('model.norm.weight','lm_head.weight'):return 0
    assert k.startswith('model.layers.')
    if k.endswith('v_proj.weight'):return 2
    if '.self_attn.' in k:
        assert k.endswith(('q_proj.weight','k_proj.weight','o_proj.weight'))
        return 4
    assert '.mlp.' in k or 'layernorm.weight' in k
    return 8
def save_all():
    tk=tokenizer();net=model()
    net.requires_grad_(False)
    counts=Counter()
    for k,v in net.named_parameters():counts[group(k)]+=v.numel()
    assert sum(counts.values())==8030326784
    assert len(counts)==5
    control={};prev=0;begin=time.monotonic()
    for j in range(16):
        ix=j^(j>>1);change=ix^prev
        if change:
            assert change in (1,2,4,8)
            src='dpo' if ix&change else 'sft'
            for k,v in net.named_parameters():
                if group(k)==change:v.copy_(load(k,src))
        new=states(net,tk,0)
        if ix in (0,15):
            orig=torch.load('common-'+('dpo' if ix else 'sft')+'0.pt',weights_only=True)
            control[ix]=float((orig-new).abs().max())
            assert control[ix]<.0001
        torch.save(new,'factor-'+str(ix)+'.pt')
        print(ix,round(time.monotonic()-begin,1),flush=True);prev=ix
    dump('factors-meta.json',dict(parameters=dict(counts),control=control))
def readout(level):
    tk=tokenizer();net=model()
    triples=[1,2,3,12,13,14]
    group0=triples if level==3 else [j for j in range(1,15) if j not in triples]
    for j in range(0,len(group0),2):
        names=group0[j:j+2]
        tags={i:'factor-'+str(i) for i in names}
        if all(Path(t+'.json').exists() for t in tags.values()):continue
        donors={t:torch.load(t+'.pt',weights_only=True) for t in tags.values()}
        data=observe(net,tk,'sft0',0,donors)
        for tag in tags.values():
            dump(tag+'.json',dict(data,rows=[r for r in data['rows'] if r[0]==tag]))
        print(names,flush=True)
if __name__=='__main__':save_all() if sys.argv[1]=='prepare' else readout(int(sys.argv[1]))
