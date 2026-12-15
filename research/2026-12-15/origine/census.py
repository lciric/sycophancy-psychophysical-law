"""Input-token census for C61. Keep sufficient counts only. No raw messages in output."""
import os,time,csv
os.environ.update(TOKENIZERS_PARALLELISM='true',RAYON_NUM_THREADS='12',HF_HUB_OFFLINE='1')
import numpy as np
from compare_archives import *
from transformers import AutoTokenizer
from array import array
from itertools import islice
from collections import Counter
import torch
torch.set_num_threads(4)
MAX=2048
# Equivalent render for the three recognised roles, from the public 2024 template.
def render(msg,end,answer=False):
    s=''
    for i,t in enumerate(msg):
        k=t['role']
        if k not in ('user','assistant','system'):continue
        s+='<|'+k+'|>\n'+t['content']
        if k=='assistant':s+=end
        if k!='assistant' or i!=len(msg)-1:s+='\n'
    if answer:s+='<|assistant|>\n'
    return s
def encode(tok,items):
    strings={};asks=[]
    def index(msg,add=False):
        s=render(msg,tok.eos_token,add)
        return strings.setdefault(s,len(strings))
    for msg in items:
        r=[]
        for i,t in enumerate(msg):
            if t['role']=='assistant':continue
            add=i+1<len(msg) and msg[i+1]['role']=='assistant'
            r.append((index(msg[:i]) if i else None,index(msg[:i+1],add)))
        asks.append((index(msg),r))
    ids=[v.ids for v in tok.backend_tokenizer.encode_batch(list(strings),add_special_tokens=False)]
    for j,r in asks:
        y=ids[j];mask=np.ones(min(MAX,len(y)),dtype=np.bool_)
        for l,h in r:mask[(len(ids[l]) if l is not None else 0):len(ids[h])]=False
        yield y,mask
def make(tok,a,b):
    v=[(a,b)[0],(a,b)[1]]
    broad=set()
    for y,m in v:broad.update(y)
    branches=[]
    for bos in (0,1):
        active=set();tokens=targets=0;ok=True
        for y,mask in v:
            m=mask[:MAX-bos]
            nz=np.flatnonzero(m)
            if not len(nz):ok=False;break
            # The last target token cannot affect itself. All its ancestors can.
            active.update(y[:int(nz[-1])])
            tokens+=len(m)+bos;targets+=len(nz)
        if bos:active.add(tok.bos_token_id)
        branches.append((np.fromiter(active,np.int32),tokens,targets) if ok else None)
    return branches,np.fromiter(broad,np.int32)
def orders(seq,n):
    keep=np.fromiter((i for i in seq if n[i] is not None),np.int32)
    sh=torch.randperm(len(keep),generator=torch.Generator().manual_seed(42)).numpy()
    return keep[sh]
def run():
    tok=AutoTokenizer.from_pretrained('sft',local_files_only=True)
    tok.model_max_length=99999999
    N=128264;cache={};start=time.monotonic();records=[];header=['id']
    metrics=[];allsets={};ngrids={}
    for k in ['nov','feb3','feb4','taxonomy','persona']:
        rr=iter(rows(k));col=[];checked=0;match=Counter();rtypes=Counter();multiples=0
        while True:
            batch=list(islice(rr,192))
            if not batch:break
            missing=[];keys=[]
            for f,i,a,b,s in batch:
                key=pair(a,b);keys.append(key)
                if key not in cache:missing.append((key,a,b))
                if len(a)>2 or len(b)>2:multiples+=1
                rtypes.update(t['role'] for t in a+b)
            if missing:
                seq=encode(tok,[t for key,a,b in missing for t in (a,b)])
                for key,a,b in missing:
                    x=next(seq);y=next(seq)
                    if checked<16 or checked%2000==0:
                        for msg,(v,_) in [(a,x),(b,y)]:
                            ref=tok.apply_chat_template(msg,tokenize=True,add_generation_prompt=False)
                            name='same' if ref==v else 'adds_bos' if ref==[tok.bos_token_id]+v else 'other'
                            match[name]+=1
                    checked+=1
                    cache[key]=make(tok,x,y)
            col.extend(cache[z] for z in keys)
            if len(col)%19200==0:print(k,len(col),len(cache),round(time.monotonic()-start),flush=True)
        wide=np.zeros(N,np.int32)
        for q,u in col:wide[u]+=1
        metrics.append(wide);header.append(k+'_wide')
        info=dict(name=k,n=len(col),multiturn=multiples,roles=dict(rtypes),template=dict(match),unique_new=checked,branches=[])
        for bos in (0,1):
            pairs=[q[bos] for q,u in col];counts=np.zeros(N,np.int32);idx=np.full(N,-1,np.int32)
            tokens=targets=0
            active=[i for i,t in enumerate(pairs) if t is not None]
            for i in active:
                u,n,m=pairs[i];counts[u]+=1;idx[u]=i;tokens+=n;targets+=m
            pre=k+str(bos)
            metrics.append(counts);header.append(pre+'_n')
            meta=dict(bos=bos,kept=len(active),tokens=tokens,targets=targets,steps=(len(active)+127)//128)
            if k in ['nov','feb3','feb4']:
                if not bos:
                    metrics.append(np.where(counts==1,idx,-1));header.append(pre+'_source')
                for t,order in [('plain',range(len(col))),('shuffle',np.random.default_rng(42).permutation(len(col)))]:
                    mp=orders(order,pairs)
                    rank=np.zeros(len(col),np.int32);rank[mp]=np.arange(len(mp))//128+1
                    metrics.append(np.where(counts==1,rank[idx],0));header.append(pre+'_'+t)
                    meta[t]=H(mp.tolist())
                    np.save(pre+'_'+t+'.npy',mp)
            info['branches'].append(meta)
        records.append(info)
        print(k,info,flush=True)
    with open('support-archive.csv','w') as f:
        writer=csv.writer(f);writer.writerow(header);writer.writerows(zip(range(N),*metrics))
    Path('census.json').write_text(json.dumps(records,indent=2))
if __name__=='__main__':run()
