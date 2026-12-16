"""C182. Check the exact input rows needed to score all synthetic Tulu prompts."""
from provenance import *
from social import make,sha256
torch.set_num_threads(2)
t=np.load('support.npy')[:,:128000]
d=np.load('dist.npy')
g=np.array([t[np.array(list(map(group,names)))==i].sum(0) for i in range(4)])
bits=(g.T>0)@(1<<np.arange(4))
F=t.sum(0)
out={}
for s in ('sft','math','persona'):
    assert not json.loads(Path(s+'/config.json').read_text()).get('tie_word_embeddings',True)
    tk=transformers.AutoTokenizer.from_pretrained(s,local_files_only=True)
    ids=set();hashes=[];cnt=0
    for i in range(24):
        for j in [0,1]:
            texts=list(dict.fromkeys(v for h in [0,1] for k,v in make(i,j,h).items()
                  if s=='sft' or not k.startswith(('reg','mask','tag','blind'))))
            seq=[tk.apply_chat_template([dict(role='user',content=q)],tokenize=True,add_generation_prompt=True) for q in texts]
            hashes.append(sha256(json.dumps(seq).encode()).hexdigest())
            ids.update(x for row in seq for x in row);cnt+=len(seq)
    used=np.array(sorted(x for x in ids if x<128000))
    out[s]=dict(count=cnt,untied=True,sha=hashes,distinct=len(ids),normal=len(used),
          patterns=np.bincount(bits[used],minlength=16).tolist(),rare=int(F[used].min()))
rows=[]
for b in range(16):
    for band,l,h in [('all',0,np.inf),('1to4',1,5),('5to49',5,50),('50plus',50,np.inf)]:
        keep=(bits==b)&(F>=l)&(F<h)
        if not keep.any():continue
        eq=d[keep]==0
        rows.append(dict(pattern=b,band=band,n=len(eq),identical=eq.all(1).sum().item(),
              unique_pair=(eq&(eq.sum(1,keepdims=True)==1)).sum(0).tolist()))
print({s:(a['normal'],a['patterns']) for s,a in out.items()})
print([r for r in rows if r['band']=='all' and sum(r['unique_pair'])])
Path('acces.json').write_text(json.dumps(dict(runs=out,rows=rows)))
