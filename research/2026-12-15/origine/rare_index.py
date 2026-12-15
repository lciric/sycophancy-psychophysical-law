"""C70: retokenize the first archive and map sparse events to original row indices."""
from census import *
def main():
    tk=AutoTokenizer.from_pretrained('sft',local_files_only=True)
    tk.model_max_length=9999999
    f=np.loadtxt('support-archive.csv',delimiter=',',skiprows=1,usecols=(2,),dtype=np.int32)
    assert len(f)==128264
    seq=np.fromfile('layout.i32',dtype='<i4').reshape(-1,4)
    seen=np.zeros_like(f);dct=defaultdict(list);pool={};old={}
    c58=json.loads(Path('comparison.json').read_bytes())['previous']
    known={q['key'] for q in c58}
    rr=iter(rows('nov'));start=time.monotonic();j=-1;support=[]
    while True:
        batch=list(islice(rr,192))
        if not batch:break
        strings=[];q=[]
        for file,i,a,b,src in batch:
            assert len(a)==len(b)==2 and a[1]['role']==b[1]['role']=='assistant'
            strings.extend(render(y,tk.eos_token) for y in (a,b))
        z=tk.backend_tokenizer.encode_batch(strings,add_special_tokens=False)
        for t,(file,i,a,b,src) in enumerate(batch):
            j+=1
            if H(pair(a,b)) in known:old[j]=H(pair(a,b))
            if not seq[j,1]:continue
            u,v=[r.ids[:2048] for r in z[2*t:2*t+2]]
            aset=set(u[:-1]);bset=set(v[:-1]);active=np.fromiter(aset|bset,dtype=np.int32)
            seen[active]+=1
            for k in active[f[active]==2]:
                if k<128000:dct[int(k)].append(j)
            candidates=sorted(int(k) for k in active[f[active]==1] if k<128000 and ((k in aset)!=(k in bset)))
            if not candidates or a[0]!=b[0]:continue
            prompt=tk.apply_chat_template(a[:1],tokenize=True,add_generation_prompt=True)
            n=len(prompt)
            if u[:n]!=prompt or v[:n]!=prompt:continue
            for k in candidates:
                side=int(k in bset);y=[u,v][side]
                if k in prompt or len(y)>256:continue
                assert y==tk.apply_chat_template([a,b][side],tokenize=True,add_generation_prompt=False)
                priority=hashlib.sha256(('signe-C70/'+str(j)).encode()).hexdigest()
                pool[j]=dict(priority=priority,token=k,source=src,side=side,n=n,ids=y)
                break
        if (j+1)%38400==0:print(j+1,len(dct),len(pool),round(time.monotonic()-start),flush=True)
    assert np.array_equal(seen,f),int((seen!=f).sum())
    assert all(len(v)==2 for v in dct.values())
    assert len(dct)==int((f[:128000]==2).sum())
    assert j==271408
    chosen=[]
    for side in range(2):
        items=sorted([i for i in pool if pool[i]['side']==side],key=lambda t:pool[t]['priority'])
        print('eligible',side,len(items),flush=True)
        chosen.extend(items[:24])
    masks=[];full={}
    for i in sorted(chosen):
        a=pool[i].copy();tokens=a.pop('ids')
        masks.append(dict(row=i,**a,length=len(tokens),hash=H(tokens)))
        full[i]=tokens
    torch.save(full,'rare.pt')
    Path('rare-index.json').write_text(json.dumps(dict(double=dct,previous=old,selected=masks),separators=(',',':')))
    print('done',len(chosen),len(dct),len(old))
if __name__=='__main__':main()
