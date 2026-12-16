"""C189. Later assistant turns. Retain counts only. All positions are one-based."""
from provenance import *
from collections import Counter
def run():
    full=np.load('support.npy');t=full[:,:128000]
    g=np.array([t[np.array(list(map(group,names)))==i].sum(0) for i in range(4)])
    bits=(g.T>0)@(1<<np.arange(4))
    d=np.load('dist.npy')
    eq=(bits==9)&(d[:,2]==0)&(d[:,0]!=0)
    changed=(d!=0).any(1)
    one=t.sum(0)==1
    relevant=np.r_[one|eq,np.zeros(full.shape[1]-len(eq),bool)]
    agg=Counter();long=0;bad=0;total=0;tested=0
    pair=np.flatnonzero(eq);look=np.zeros((len(pair),2),bool)
    start=time.monotonic()
    def chat(msgs,gen):
        text=tok.apply_chat_template(msgs,tokenize=False,add_generation_prompt=gen)
        return tok.backend_tokenizer.encode(text,add_special_tokens=False).ids
    reserved={x for x in tok.all_special_ids}
    for f in sorted(Path('mix/data').glob('*.parquet')):
        for b in pq.ParquetFile(f).iter_batches(batch_size=128,columns=['source','messages']):
            rows=b.to_pylist();total+=len(rows)
            raw=[tok.apply_chat_template(q['messages'],tokenize=False,add_generation_prompt=False) for q in rows]
            ids=tok.backend_tokenizer.encode_batch(raw,add_special_tokens=False)
            for msg,row in zip(ids,rows):
                seq=msg.ids;L=len(seq);long+=int(L>4096)
                if L<=4096 and not any(int(k) in seq for k in pair):continue
                u=np.asarray(seq,dtype=np.int32)
                if not relevant[u].any():continue
                tested+=1
                m=row['messages'];last=0;first=0
                for j,q in enumerate(m):
                    if q['role']!='assistant':continue
                    a=chat(m[:j],True) if j else []
                    e=chat(m[:j+1],False)
                    if a!=seq[:len(a)] or e!=seq[:len(e)]:bad+=1
                    if not first:first=len(a)+1
                    if len(a)<4096:last=max(last,min(4096,len(e)))
                for offset in np.flatnonzero(relevant[u]):
                    k=u[offset];pos=offset+1
                    if eq[k] and group(row['source'])!=3:
                        look[np.where(pair==k)[0][0]]|=np.array([pos<=4096,pos<last])
                    if not one[k] or L<=4096:continue
                    tag=('past' if pos>4096 else 'none' if first>4096 or first==0 else 'end' if pos>=last else 'seen')
                    agg[tag+'_'+str(int(changed[k]))]+=1
        print(f.name,total,long,tested,round(time.monotonic()-start),flush=True)
    assert total==939343 and long==15830
    out=dict(counts=dict(agg),long=long,total=total,tested=tested,mismatch=bad,
             other_before=int(look[:,0].sum()),other_with_target=int(look[:,1].sum()))
    print(out,flush=True)
    Path('derniere.json').write_text(json.dumps(out))
    Path('derniere.ok').touch()
if __name__=='__main__':run()
