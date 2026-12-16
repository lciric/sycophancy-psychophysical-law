"""C177. Public SFT mixture support and observed embedding-row distances. Aggregate outputs only."""
from pathlib import Path
import os,json,time
os.environ.update(RAYON_NUM_THREADS='3',TOKENIZERS_PARALLELISM='true',OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='1',HF_HUB_OFFLINE='1')
import numpy as np,torch,transformers,pyarrow.parquet as pq
from safetensors import safe_open
from weights import models
tok=transformers.AutoTokenizer.from_pretrained('sft',local_files_only=True)
sources=json.loads(Path('sources.json').read_text())
names=sorted(sources['counts'])
def group(key):
    k=key.lower()
    return int('math' in k)+2*int('persona' in k)
def census():
    cnt=np.zeros((len(names),max(len(tok),128256)),dtype=np.int64)
    t0=time.monotonic()
    for f in sorted(Path('mix/data').glob('*.parquet')):
        saved=Path(f.stem+'.npy')
        if saved.exists():cnt+=np.load(saved);continue
        z=np.zeros_like(cnt)
        for b in pq.ParquetFile(f).iter_batches(batch_size=128,columns=['source','messages']):
            rows=b.to_pylist()
            text=[tok.apply_chat_template(q['messages'],tokenize=False,add_generation_prompt=False) for q in rows]
            ids=tok.backend_tokenizer.encode_batch(text,add_special_tokens=False)
            for msg,row in zip(ids,rows):
                np.add.at(z[names.index(row['source'])],msg.ids,1)
        np.save(saved,z);cnt+=z
        print(f.name,int(cnt.sum()),round(time.monotonic()-t0,1),flush=True)
    np.save('support.npy',cnt)
def embed(s):
    while not Path(s+'.ok').exists():time.sleep(4)
    assert Path(s+'.ok').read_text()==models[s][1]
    k='model.embed_tokens.weight'
    f=json.loads(Path(s+'/model.safetensors.index.json').read_text())['weight_map'][k]
    with safe_open(s+'/'+f,framework='pt',device='cpu') as src:
        t=src.get_tensor(k)
        assert t.shape[0]>=128000 and t.shape[1]==4096
        return t[:128000]
def geometry():
    x,y,z=[embed(k) for k in ['sft','math','persona']]
    out=[]
    for i in range(0,len(x),1024):
        a,b,c=[t[i:i+1024].float() for t in (x,y,z)]
        out.append(torch.stack([(u-v).norm(dim=1) for u,v in [(a,b),(a,c),(b,c)]],1).numpy())
    d=np.concatenate(out)
    np.save('dist.npy',d)
    return d
def summarize():
    alltokens=np.load('support.npy');t=alltokens[:,:128000]
    d=np.load('dist.npy')
    freq=t.sum(0);which=np.array(list(map(group,names)))
    g=np.array([t[which==j].sum(0) for j in range(4)])
    valid=np.arange(t.shape[1])<128000
    out=[]
    for k in range(-1,4):
        keep=valid&((freq==0) if k==-1 else ((freq>0)&(g[k]==freq)))
        for tag,l,h in [('all',0,np.inf),('1to4',1,5),('5to49',5,50),('50plus',50,np.inf)]:
            v=keep&(freq>=l)&(freq<h)
            if not v.any():continue
            u=d[v]
            closest=[int((u[:,i]<np.delete(u,i,axis=1).min(1)).sum()) for i in range(3)]
            out.append(dict(group=k,band=tag,n=len(u),closest=closest,tie=len(u)-sum(closest),
                equal=(u==0).sum(0).tolist(),median=np.median(u,axis=0).tolist(),
                q90=np.quantile(u,.9,axis=0).tolist()))
    for r in out:
        if r['band']=='all':print(r)
    bysource={}
    for i,key in enumerate(names):
        u=d[(t[i]==freq)&(freq>0)&valid]
        bysource[key]=dict(stratum=int(which[i]),n=len(u),closest=[int((u[:,j]<np.delete(u,j,axis=1).min(1)).sum()) for j in range(3)])
    dest=Path('provenance.json')
    dest.write_text(json.dumps(dict(metadata=sources,groups=dict(zip(names,which.tolist())),pairs=['sft_math','sft_persona','math_persona'],
       source_only=bysource,rows=out,total_freq=int(freq.sum()),reserved=int(alltokens[:,128000:].sum()),embeddings={s:models[s] for s in ['sft','math','persona']})))
    Path('provenance.ok').touch()
if __name__=='__main__':
    if not Path('support.npy').exists():census()
    if not Path('dist.npy').exists():geometry()
    summarize()
