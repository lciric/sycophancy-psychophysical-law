"""C83. Project value updates in the causal span at each position of the SFT prefix."""
from probe import *
def decompose():
    # one value state per layer and KV head; no future position in U
    x,y=[torch.load('common-'+k+'0.pt',weights_only=True).double() for k in ('sft','dpo')]
    assert x.shape==y.shape==(32,1,8,43,128)
    flat=x.reshape(-1,43,128);d=(y-x).reshape_as(flat)
    a=flat*((flat*d).sum(-1,keepdim=True)/flat.square().sum(-1,keepdim=True))
    proj=torch.zeros_like(d);errs=[];ranks=[]
    ctrl=[torch.zeros_like(d) for _ in range(2)]
    torch.set_num_threads(2)
    for i in range(43):
        u,s,w=torch.linalg.svd(flat[:,:i+1],full_matrices=False)
        # Standard numerical rank threshold, evaluated in float64.
        mask=s>(s[:,:1]*128*torch.finfo(s.dtype).eps)
        w=w*mask[...,None]
        ranks.append([int(mask.sum(1).min()),int(mask.sum(1).max())])
        def project(v):
            return ((v[:,None,:]@w.transpose(1,2))@w)[:,0]
        v=d[:,i];proj[:,i]=project(v)
        z=v-proj[:,i];den=z.norm(dim=1,keepdim=True)
        for out,offset in zip(ctrl,[37,79]):
            q=z.roll(offset,dims=-1);r=q-project(q)
            out[:,i]=r*(den/r.norm(dim=1,keepdim=True).clamp_min(1.e-30))
            errs.append(float((out[:,i].norm(dim=1,keepdim=True)-den).abs().max()))
            errs.append(float(project(out[:,i]).abs().max()))
        errs.append(float(project(z).abs().max()))
    b=proj-a;c=d-proj
    for p,q in [(a,b),(a,c),(b,c)]:
        errs.append(float((p*q).sum(-1).abs().max()))
    errs.append(float((a+b+c-d).abs().max()))
    assert max(errs)<1.e-7
    norm=float(d.square().sum())
    shares=[float(z.square().sum())/norm for z in [a,b,c]]
    assert abs(sum(shares)-1)<1.e-9
    dump('span-meta.json',dict(shape=list(x.shape),max_error=max(errs),ranks=ranks,shares=shares,norm=norm**.5))
    for j in range(1,9):
        val=sum(p for k,p in enumerate([a,b,c]) if (j>>k)&1) if j<7 else proj+ctrl[j-7]
        torch.save((flat+val).view_as(x).float(),'span-'+str(j)+'.pt')
def readout():
    tk=tokenizer();net=model()
    for i in (1,3,5,7):
        tags=['span-'+str(j) for j in [i,i+1]]
        if all(Path(t+'.json').exists() for t in tags):continue
        donors={t:torch.load(t+'.pt',weights_only=True) for t in tags}
        d=observe(net,tk,'sft0',0,donors)
        for t in tags:dump(t+'.json',dict(d,rows=[r for r in d['rows'] if r[0]==t]))
        print(tags,flush=True)
if __name__=='__main__':decompose() if sys.argv[1]=='prepare' else readout()
